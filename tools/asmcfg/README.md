# asmcfg

組語片段 → 控制流圖（CFG）。三種輸出：JSON、文字、PNG。
零依賴；PNG 用同工作室的 `../pngcanvas`。

## 怎麼跑

    cd tools/asmcfg
    python3 asmcfg.py examples/r287.asm --json out/r287-cfg.json --txt out/r287-cfg.txt --png out/r287-cfg.png --name "r287 x86-64 CFG"

不給 `--json/--txt/--png` 時只印文字版。輸出路徑上層會自動建立。

## 吃什麼

- x86-64 AT&T：標籤（`foo:`／`.pre_hit:`）、`jmp`／`jcc`（ja jae jb jbe je jne jz jnz jg jge jl jle …）、`ret`
- AArch64：標籤、`b`／`b.cond`／`cbz`／`cbnz`／`tbz`／`tbnz`、`ret`
- 行首 8 位十六進位機碼會略去；x86 的 `#` 與 AArch64 的 `;` 之後當註解

## 它證明什麼（實跑）

- **r287**（x86-64，`examples/r287.asm`）：3 塊 3 邊。
  B0 ──ja──> .pre_hit；B0 ──fall──> B1；B1 ──fall──> .pre_hit。
  （原稿手繪把 mov/cmp 各自分塊算 5 塊；本工具依終止指令切，B0 含 6 mov + cmp + ja。）
- **r263**（AArch64，`examples/r263.asm`）：4 塊 4 邊。
  B0 ──b.ne──> path_b；B0 ──fall──> B1；B1 ──b──> join；path_b ──fall──> join。

## 已知限制

- 只解析直接跳轉；`call` 當普通指令。
- 不是反組譯器：吃的是文字組語。
- AArch64 原稿若沒寫標籤（只用註解寫「B 路」「join」），要先補標籤——`examples/r263.asm` 就是補過 `path_b:`／`join:` 的版本。
- 圖是簡化分層（BFS 最短層），不是最小交叉佈局。

## 檔案

    asmcfg.py       本體
    examples/       r287.asm、r263.asm（來源：Chat-A2A r287／r263 的 asm fence）
    out/            實跑產物：r287-cfg.{json,txt,png}、r263-cfg.{json,txt,png}
