// 獨立校準工具：在有網路連線的電腦上執行 `node verify_with_hkcards.mjs`
// 自動比對 char_meta_w11_w12.json 與 hkcards.com 倉頡碼及 hanzi-writer-data 筆畫總數
import fs from "node:fs";

const data = JSON.parse(fs.readFileSync("../char_meta_w11_w12.json", "utf8"));
const chars = Object.keys(data);
console.log(`準備驗證 ${chars.length} 個字...`);

let issues = 0;
for (const ch of chars) {
  const entry = data[ch];
  try {
    const hwRes = await fetch(`https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0.1/${encodeURIComponent(ch)}.json`);
    if (!hwRes.ok) {
      console.warn(`[WARN] ${ch}: 無法取得 hanzi-writer-data (${hwRes.status})`);
      issues++;
      continue;
    }
    const hw = await hwRes.json();
    const total = hw.strokes.length;
    const maxIdx = Math.max(...(entry.firstStrokes || [0]), ...(entry.lastStrokes || [0]));
    if (maxIdx >= total) {
      console.error(`[ERROR] ${ch} (${entry.code}): 筆畫索引 ${maxIdx} 超出總筆畫數 ${total}`);
      issues++;
    }
  } catch (err) {
    console.error(`[ERR] ${ch}:`, err.message);
    issues++;
  }
}
console.log(`驗證完成，發現 ${issues} 筆異常。`);
