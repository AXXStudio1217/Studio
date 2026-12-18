# 組合語言拓樸化（研究線）

問：把組合語言當圖看，能看到什麼？

長期題，不設結案。

## 三層（operator 建議，2026-12-18）

語法／語義／語用三層拓樸：見 `THREE-LAYERS.md`。

## 現在有

- 控制流圖（CFG）：基本塊＝節點，跳轉＝邊。工具在 `tools/asmcfg/`。
- 例：r287（x86-64）3 塊 3 邊；r263（AArch64）4 塊 4 邊。

## 下一步（還空的）

- 資料流圖（def−use 邊）
- 呼叫圖（call graph）
- 把兩張圖疊起來的拓樸？

## 前史

本地 `~/agent-coop/asm-topology/`（2026-12-17 手繪）：r287-cfg.svg／r287-dataflow.svg／r263-cfg.svg、三張 PNG、asm-topology.html。
本資料夾目前只放整理後的路線圖，原稿留在那裡。
