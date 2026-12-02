#!/usr/bin/env python3
"""Automated backtest validator for P4 Sucheng character stroke metadata (R1-R34)."""

import argparse
import json
import sys

VALID_24_ALPHA = set("ABCDEFGHIJKLMNOPQRSTUVWXY") - {"X"}

CORE_RULES = [
    ("R1: 彳(竹人)首碼竹僅取[0](1筆)", ["得", "後", "從", "很", "行"],
     lambda e: e["firstStrokes"] == [0], "firstStrokes == [0]"),
    ("R2: 冫(戈一)/礻(戈火)首碼戈僅取[0](1筆)", ["次", "冷", "福", "禍"],
     lambda e: e["firstStrokes"] == [0], "firstStrokes == [0]"),
    ("R3: 阝在左首碼弓僅取[0](1筆)", ["陽", "院"],
     lambda e: e["firstStrokes"] == [0], "firstStrokes == [0]"),
    ("R4: 巾(中月)尾碼月僅取外框2筆", ["常", "布", "希"],
     lambda e: len(e["lastStrokes"]) == 2, "len(lastStrokes) == 2"),
    ("R5: 耂(十大)首碼十僅取[0,1](2筆)", ["老", "者", "都"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R6: 衤在左整組5筆皆屬中", ["被"],
     lambda e: e["firstStrokes"] == [0, 1, 2, 3, 4], "firstStrokes == [0,1,2,3,4]"),
    ("R7: 辶(卜)固定取3筆", ["這", "過", "還", "道", "進", "遠", "迷", "退", "近", "達"],
     lambda e: len(e["firstStrokes"]) == 3, "len(firstStrokes) == 3"),
    ("R8: 糸(女火)首碼女取上幺3筆", ["經", "給", "總", "紅", "紀", "結"],
     lambda e: e["firstStrokes"] == [0, 1, 2], "firstStrokes == [0, 1, 2]"),
    ("R9a: 氵(水)首碼3筆", ["沒", "法", "活", "浪", "酒", "波", "游", "河", "激", "治", "洲"],
     lambda e: e["firstStrokes"] == [0, 1, 2], "firstStrokes == [0, 1, 2]"),
    ("R9b: 艹(廿)首碼3筆", ["著", "落", "夢", "花"],
     lambda e: e["firstStrokes"] == [0, 1, 2], "firstStrokes == [0, 1, 2]"),
    ("R9c: 亻(人)首碼2筆", ["他", "個", "們", "你", "作", "但", "伯", "候", "保", "休"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R9d: 宀(十)首碼3筆", ["家", "它", "宮", "字", "客", "密", "究", "案"],
     lambda e: e["firstStrokes"] == [0, 1, 2], "firstStrokes == [0, 1, 2]"),
    ("R9e: 忄/扌/女在左首碼3筆", ["情", "把", "搖", "提", "擔", "投", "持", "揮", "批", "她", "好", "如", "姐"],
     lambda e: e["firstStrokes"] == [0, 1, 2], "firstStrokes == [0, 1, 2]"),
    ("R9f: 止(卜)首碼2筆", ["些", "此", "止"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R10: 單一橫/撇/點首碼僅1筆", ["一", "不", "到", "可", "下", "而", "天", "的", "我", "生", "看", "與", "之", "為", "香", "房", "段", "露", "白", "釋", "亞", "麗", "息", "顧", "制", "委", "副"],
     lambda e: len(e["firstStrokes"]) == 1, "len(firstStrokes) == 1"),
    ("R12: 單碼字尾碼必須為空", ["一", "人", "大", "中", "心", "手", "日", "木", "女"],
     lambda e: e["lastShape"] is None and e["lastStrokes"] == [], "lastShape is None"),
    ("R15: 連續同字根弓弓(承)首碼只取[0](1筆)", ["承"],
     lambda e: e["firstStrokes"] == [0], "firstStrokes == [0]"),
    ("R16: 子(ND)及子字底尾碼木(D)取亅一(2筆)", ["子", "學", "好", "字", "游"],
     lambda e: len(e["lastStrokes"]) == 2, "len(lastStrokes) == 2"),
    ("R17: 目/自尾碼山(U)取外框3筆", ["看", "道", "自"],
     lambda e: len(e["lastStrokes"]) == 3 and e["lastStrokes"][-1] - e["lastStrokes"][0] >= 4, "3-stroke outer U-frame"),
    ("R18: 力/方尾碼尸(S_dao)僅取折鉤1筆", ["成", "動", "方", "助", "房", "功", "勝"],
     lambda e: len(e["lastStrokes"]) == 1, "len(lastStrokes) == 1"),
    ("R19: 艮作尾碼女(V)取3筆", ["很", "退"],
     lambda e: len(e["lastStrokes"]) == 3, "len(lastStrokes) == 3"),
    ("R20a: 隹尾碼土(G)取3筆", ["進", "雜"],
     lambda e: len(e["lastStrokes"]) == 3, "len(lastStrokes) == 3"),
    ("R20b: 感首碼戈(I)取[0,6,7,8](不含左撇)", ["感"],
     lambda e: e["firstStrokes"] == [0, 6, 7, 8], "firstStrokes == [0, 6, 7, 8]"),
    ("R21: 反犬旁犭(K_quan)首碼大僅取前2筆", ["犯"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R23a: 宮(10筆)尾碼口為[7,8,9]", ["宮"],
     lambda e: e["lastStrokes"] == [7, 8, 9], "lastStrokes == [7, 8, 9]"),
    ("R23b: 夢(13筆)尾碼夕為[10,11,12]", ["夢"],
     lambda e: e["lastStrokes"] == [10, 11, 12], "lastStrokes == [10, 11, 12]"),
    ("R23c: 阝在右(部/哪/都/那)末筆索引精準", ["部", "哪", "都", "那"],
     lambda e: len(e["lastStrokes"]) == 1, "len(lastStrokes) == 1"),
    ("R23d: 裝首碼女不含豎筆", ["裝"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R25: 目作首碼月(B_rou)僅取前4筆", ["睡", "具"],
     lambda e: e["firstStrokes"] == [0, 1, 2, 3], "firstStrokes == [0, 1, 2, 3]"),
    ("R26: 臣作首碼尸(S_fang)取外框[0,1,5]", ["堅", "臨"],
     lambda e: e["firstStrokes"] == [0, 1, 5], "firstStrokes == [0, 1, 5]"),
    ("R26b: 堅(11筆)尾碼土為[8,9,10]", ["堅"],
     lambda e: e["lastStrokes"] == [8, 9, 10], "lastStrokes == [8, 9, 10]"),
    ("R29c: 骨(9筆)尾碼月為[5,6,7,8]", ["骨"],
     lambda e: e["lastStrokes"] == [5, 6, 7, 8], "lastStrokes == [5, 6, 7, 8]"),
    ("R27: 貴首碼中(4筆)不含長橫", ["貴"],
     lambda e: e["firstStrokes"] == [0, 1, 2, 3], "firstStrokes == [0, 1, 2, 3]"),
    ("R28: 整首碼束(木)取全字7筆", ["整"],
     lambda e: e["firstStrokes"] == [0, 1, 2, 3, 4, 5, 6], "firstStrokes == [0..6]"),
    ("R29a: 骨首碼月(B_jiong)僅取外框[0,1]", ["骨"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R29b: 管尾碼下口為[9,12,13]", ["管"],
     lambda e: e["lastStrokes"] == [9, 12, 13], "lastStrokes == [9, 12, 13]"),
    ("R30: 力作首碼大(K_da)僅取斜撇1筆", ["加"],
     lambda e: e["firstStrokes"] == [1], "firstStrokes == [1]"),
    ("R31: 車作尾碼十(J_shi)僅取底部2筆", ["軍", "揮"],
     lambda e: len(e["lastStrokes"]) == 2, "len(lastStrokes) == 2"),
    ("R32: 陽(11筆)尾碼竹為[10]", ["陽"],
     lambda e: e["lastStrokes"] == [10], "lastStrokes == [10]"),
    ("R33: 典首碼廿僅取內框[2,3,4,5]", ["典"],
     lambda e: e["firstStrokes"] == [2, 3, 4, 5], "firstStrokes == [2, 3, 4, 5]"),
    ("R34a: 院(9筆)尾碼山為[8]", ["院"],
     lambda e: e["lastStrokes"] == [8], "lastStrokes == [8]"),
    ("R34b: 禍(13筆)尾碼口為[10,11,12]", ["禍"],
     lambda e: e["lastStrokes"] == [10, 11, 12], "lastStrokes == [10, 11, 12]"),
    ("R34c: 顧(21筆)尾碼八為[19,20]", ["顧"],
     lambda e: e["lastStrokes"] == [19, 20], "lastStrokes == [19, 20]"),
    ("R35a: 差首碼廿(T_bing)為[0,1,2]", ["差"],
     lambda e: e["firstStrokes"] == [0, 1, 2], "firstStrokes == [0, 1, 2]"),
    ("R35b: 達尾碼手(Q)為[6,7,8]", ["達"],
     lambda e: e["lastStrokes"] == [6, 7, 8], "lastStrokes == [6, 7, 8]"),
    ("R35c: 商(11筆)尾碼口為[8,9,10]", ["商"],
     lambda e: e["lastStrokes"] == [8, 9, 10], "lastStrokes == [8, 9, 10]"),
    ("R36a: 全尾碼土為[3,4,5]", ["全"],
     lambda e: e["lastStrokes"] == [3, 4, 5], "lastStrokes == [3, 4, 5]"),
    ("R36b: 聖尾碼土為[10,11,12]", ["聖"],
     lambda e: e["lastStrokes"] == [10, 11, 12], "lastStrokes == [10, 11, 12]"),
    ("R36c: 將首碼女不含豎筆", ["將"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R36d: 鐵尾碼土為[14,15,16]", ["鐵"],
     lambda e: e["lastStrokes"] == [14, 15, 16], "lastStrokes == [14, 15, 16]"),
    ("R37a: 醫首碼匚為[0,6]、尾碼酉外框囗為[12,13,17]", ["醫"],
     lambda e: e["firstStrokes"] == [0, 6] and e["lastStrokes"] == [12, 13, 17], "first=[0,6], last=[12,13,17]"),
    ("R37b: 酒尾碼酉外框囗為[4,5,9]", ["酒"],
     lambda e: e["lastStrokes"] == [4, 5, 9], "lastStrokes == [4, 5, 9]"),
    ("R38a: 雲尾碼厶(I_si)為[10,11]", ["雲"],
     lambda e: e["lastShape"] == "I_si" and e["lastStrokes"] == [10, 11], "lastShape=I_si, last=[10,11]"),
    ("R39a: 夕(N_zhe)取前2筆丿𠃌(名/多/夥)", ["名", "多"],
     lambda e: e["firstStrokes"] == [0, 1], "firstStrokes == [0, 1]"),
    ("R39b: 夥尾碼夕(N_zhe)為[11,12]", ["夥"],
     lambda e: e["lastStrokes"] == [11, 12], "lastStrokes == [11, 12]"),
    ("R39c: 錢/我尾碼為完整戈(I_ge)", ["錢", "我"],
     lambda e: e["lastShape"] == "I_ge" and len(e["lastStrokes"]) >= 3, "lastShape=I_ge, len>=3"),
    ("R40a: 幾首碼女僅取[0]、尾碼戈取[8](I_dian)", ["幾"],
     lambda e: e["firstStrokes"] == [0] and e["lastShape"] == "I_dian" and e["lastStrokes"] == [8], "first=[0], last=[8]"),
    ("R40b: 機尾碼戈取[12](I_dian)", ["機"],
     lambda e: e["lastShape"] == "I_dian" and e["lastStrokes"] == [12], "lastShape=I_dian, last=[12]"),
    ("R39d: 解/洋尾碼手(Q)取下3筆", ["解"],
     lambda e: e["lastStrokes"] == [10, 11, 12], "lastStrokes == [10, 11, 12]"),
    ("R39e: 洋尾碼手(Q)為[6,7,8]", ["洋"],
     lambda e: e["lastStrokes"] == [6, 7, 8], "lastStrokes == [6, 7, 8]"),
]


def run_backtest(meta: dict, target_chars=None) -> list:
    if target_chars is None:
        target_chars = list(meta.keys())

    violations = []
    for ch in target_chars:
        if ch not in meta:
            violations.append((ch, "INV0: 缺漏字元", "present in meta", None, None))
            continue
        e = meta[ch]
        code = e.get("code", "")
        if not code or any(c not in VALID_24_ALPHA for c in code):
            violations.append((ch, "INV1: code 必須為有效24字母", "valid 24 alpha", code, None))
        if not e.get("firstStrokes"):
            violations.append((ch, "INV2: 首碼筆畫不可為空", "non-empty firstStrokes", e.get("firstStrokes"), None))
        if not e.get("firstShape") or (code and e["firstShape"][0] != code[0]):
            violations.append((ch, "INV3: firstShape 與 code 首碼不一致", code[:1], e.get("firstShape"), None))
        if e.get("firstShape") == "K_quan" and len(e.get("firstStrokes", [])) != 2:
            violations.append((ch, "INV8: K_quan 首碼必為2筆", "len == 2", e.get("firstStrokes"), None))
        if e.get("firstShape") == "B_jiong" and len(e.get("firstStrokes", [])) != 2:
            violations.append((ch, "INV11: B_jiong 首碼必為2筆", "len == 2", e.get("firstStrokes"), None))
        if e.get("firstShape") == "B_rou" and len(e.get("firstStrokes", [])) != 4:
            violations.append((ch, "INV12: B_rou 首碼必為4筆", "len == 4", e.get("firstStrokes"), None))
        if len(code) == 1:
            if e.get("lastShape") is not None or e.get("lastStrokes"):
                violations.append((ch, "INV4: 單碼字尾碼必須為空", "null/[]", e.get("lastShape"), e.get("lastStrokes")))
        else:
            if not e.get("lastShape") or e["lastShape"][0] != code[1]:
                violations.append((ch, "INV5: lastShape 與 code 尾碼不一致", code[1:2], e.get("lastShape"), None))
            if not e.get("lastStrokes"):
                violations.append((ch, "INV6: 雙碼字尾碼筆畫不可為空", "non-empty lastStrokes", None, e.get("lastStrokes")))
            elif set(e["firstStrokes"]) == set(e["lastStrokes"]):
                violations.append((ch, "INV7: 首尾碼筆畫不可完全重疊", "distinct", e.get("firstStrokes"), e.get("lastStrokes")))
            if e.get("lastShape") == "U_shuzhe" and len(e.get("lastStrokes", [])) != 1:
                violations.append((ch, "INV9: U_shuzhe 尾碼必為1筆", "len == 1", None, e.get("lastStrokes")))
            if e.get("lastShape") == "S_dao" and len(e.get("lastStrokes", [])) != 1:
                violations.append((ch, "INV10: S_dao 尾碼必為1筆", "len == 1", None, e.get("lastStrokes")))
            if e.get("lastShape") == "H_pie" and len(e.get("lastStrokes", [])) != 1:
                violations.append((ch, "INV13: H_pie 尾碼必為1筆", "len == 1", None, e.get("lastStrokes")))
            if e.get("lastShape") == "I_si" and len(e.get("lastStrokes", [])) != 2:
                violations.append((ch, "INV18: I_si(厶) 尾碼必為2筆", "len == 2", None, e.get("lastStrokes")))

        # INV14: Non-contiguous firstStrokes whitelist (prevents accidental split indices like 醫 [0,10])
        fs = e.get("firstStrokes", [])
        NON_CONTIG_FIRST_OK = {"來", "國", "成", "回", "因", "感", "圍", "堅", "臨", "醫"}
        if len(fs) >= 2 and (fs[-1] - fs[0] != len(fs) - 1) and ch not in NON_CONTIG_FIRST_OK:
            violations.append((ch, "INV14: 首碼出現未經核准的非連續筆畫索引", "contiguous or whitelisted", fs, None))
        # INV15: W_wei must be 3-stroke outer frame
        if e.get("firstShape") == "W_wei" and len(fs) != 3:
            violations.append((ch, "INV15a: W_wei 首碼必為3筆外框", "len == 3", fs, None))
        if e.get("lastShape") == "W_wei" and len(e.get("lastStrokes", [])) != 3:
            violations.append((ch, "INV15b: W_wei 尾碼必為3筆外框", "len == 3", None, e.get("lastStrokes")))
        # INV16: Overly long stroke arrays (>= 5) whitelist by verified shape
        LONG_FIRST_SHAPES_OK = {"L_shu", "L_yi", "D_mu", "S_fang", "W_tian", "T_ye", "H_zhutou", "J_shi", "C_jin"}
        LONG_LAST_OK = {"樣", "當", "福"}   # 氺5, 田5, 田5
        if len(fs) >= 5 and e.get("firstShape") not in LONG_FIRST_SHAPES_OK:
            violations.append((ch, "INV16a: 首碼筆畫數 >= 5 須經核准", "len < 5 or whitelisted shape", fs, None))
        if len(e.get("lastStrokes", [])) >= 5 and ch not in LONG_LAST_OK:
            violations.append((ch, "INV16b: 尾碼筆畫數 >= 5 須經核准", "len < 5 or whitelisted", None, e.get("lastStrokes")))

    target_set = set(target_chars)
    for rname, chars, fn, desc in CORE_RULES:
        for ch in chars:
            if ch in target_set and ch in meta:
                if not fn(meta[ch]):
                    violations.append((ch, rname, desc, meta[ch].get("firstStrokes"), meta[ch].get("lastStrokes")))
    return violations


def main():
    parser = argparse.ArgumentParser(description="Backtest P4 Sucheng char_meta JSON against R1-R34.")
    parser.add_argument("--data", default="artifacts/file_generation/ttl=63d/intermediate/P4_速成打字學習教具/char_meta_w11_w12.json")
    parser.add_argument("--chars", default="")
    args = parser.parse_args()

    with open(args.data, encoding="utf-8") as f:
        meta = json.load(f)

    target_chars = list(dict.fromkeys(args.chars)) if args.chars else list(meta.keys())
    violations = run_backtest(meta, target_chars)

    # Verify index.html option <-> WORD_BANKS parity
    import os, re
    html_path = os.path.join(os.path.dirname(args.data), "index.html")
    if os.path.exists(html_path):
        with open(html_path, encoding="utf-8") as hf:
            h = hf.read()
        opts = re.findall(r"<option value=\"(W\d+_HW\d+)\">", h)
        wb_m = re.search(r"WORD_BANKS\s*=\s*(\{.*?\});", h, re.S)
        wb_str = wb_m.group(1) if wb_m else ""
        for opt in opts:
            mm = re.search(rf"{opt}:\s*\{{[^}}]*chars:\s*\"([^\"]+)\"", wb_str)
            if not mm:
                violations.append((opt, "HTML1: 選單項目缺少 WORD_BANKS 定義", "defined in WORD_BANKS", None, None))
            else:
                for ch in mm.group(1):
                    if ch not in meta:
                        violations.append((ch, f"HTML2: {opt} 字元未收錄於 char_meta", "in meta", None, None))

        # Verify RADICAL_GROUPS completeness, SVG integrity, and char_meta shape parity
        rg_m = re.search(r"const RADICAL_GROUPS\s*=\s*(\[.*?\]);", h, re.S)
        if not rg_m:
            violations.append(("RADICAL_GROUPS", "HTML3: 找不到 RADICAL_GROUPS 定義", "present in index.html", None, None))
        else:
            rg_txt = rg_m.group(1)
            rg_keys = set(re.findall(r'key:\s*"([A-Z])"', rg_txt))
            if rg_keys != VALID_24_ALPHA:
                violations.append(("RADICAL_GROUPS", "HTML3: 24主字根鍵位不完整", sorted(VALID_24_ALPHA), sorted(rg_keys), None))
            shape_entries = re.findall(r'\{\s*id:\s*"([^"]+)"[^}]*?svg:\s*\'([^\']*)\'', rg_txt, re.S)
            seen_ids = set()
            for sid, svg_code in shape_entries:
                if sid in seen_ids:
                    violations.append((sid, "HTML4: RADICAL_GROUPS 出現重複字形 ID", "unique id", sid, None))
                seen_ids.add(sid)
                if len(svg_code.strip()) < 20:
                    violations.append((sid, "HTML4: 輔助字形 SVG 路徑為空或過短", "len >= 20", len(svg_code), None))
            for ch in target_chars:
                if ch in meta:
                    fs = meta[ch].get("firstShape")
                    ls = meta[ch].get("lastShape")
                    if fs and fs not in seen_ids:
                        violations.append((ch, "HTML5: firstShape 不存在於 RADICAL_GROUPS", "in RADICAL_GROUPS", fs, None))
                    if ls and ls not in seen_ids:
                        violations.append((ch, "HTML5: lastShape 不存在於 RADICAL_GROUPS", "in RADICAL_GROUPS", ls, None))

        # INV17: js/char_meta.js <-> char_meta JSON exact parity
        js_cm_path = os.path.join(os.path.dirname(args.data), "js", "char_meta.js")
        if os.path.exists(js_cm_path):
            with open(js_cm_path, encoding="utf-8") as jf:
                jtxt = jf.read().strip()
            if jtxt.startswith("window.CHAR_META = "):
                jtxt = jtxt[len("window.CHAR_META = "):].rstrip(";")
            jdata = json.loads(jtxt)
            if jdata != meta:
                violations.append(("js/char_meta.js", "INV17: js/char_meta.js 與 JSON 資料不同步", "exact match", len(jdata), len(meta)))

    print(f"=== 回測報告 ({args.data}) ===" )
    print(f"回測總字數: {len(target_chars)} 字")
    print(f"發現違規數: {len(violations)}")
    for v in violations:
        print("  [FAIL]", v)
    sys.exit(1 if violations else 0)


if __name__ == "__main__":
    main()
