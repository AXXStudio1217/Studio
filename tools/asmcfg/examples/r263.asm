; r263.asm — from Chat-A2A r263 (2026-12-16) asm fence.
; NOTE: the original uses comments only (no label lines); two labels below
; (path_b, join) were added by hand so asmcfg can resolve the branch targets.
; r263 ARM64 開盤（x0=state 指標 x1=空堆疊頂 x2=令 1 到／0 未到）
; state 10 格，同 q18 版型；x1 給空堆疊頂（= array base+16），第一筆 push 落 base
AA0003E6    mov  x6, x0           ; 存 state 指標
D2800220    movz x0, #17          ; 題號 17
AA0103E7    mov  x7, x1           ; 堆疊起點（空頂）
910003E9    mov  x9, sp           ; 存呼叫端 sp
910000FF    mov  sp, x7           ; 切到會場堆疊
D2800005    movz x5, #0           ; 預設頂號 0（B 路）
D2800023    movz x3, #1           ; 預設 rdx=1（A 路）
F100045F    subs xzr, x2, #1      ; cmp 令, #1
540000C1    b.ne path_b           ; 令未到 → B 路（+6 字）
D10043FF    sub  sp, sp, #16      ; ── A 路（令到）
D280D4A5    movz x5, #1701        ; 新卡 1701
F90003E5    str  x5, [sp]         ; push 1701
D280002C    movz x12, #1          ; 旗標 1（重啟成立）
14000003    b    join             ; 跳 +3 字
path_b:                     ; ← 原稿無標籤（註解寫 B 路），為工具補上
D2800003    movz x3, #0           ; ── B 路（令未到）：rdx=0
D280000C    movz x12, #0          ; 旗標 0（維持停等）
join:                       ; ← 原稿註解寫 join：最終 sp
910003EB    mov  x11, sp          ; join：最終 sp
D2800021    movz x1, #1           ; rbx=1（提問）
D2800042    movz x2, #2           ; rcx=2（未定）
D2800024    movz x4, #1           ; rsi=1（q17 碼表 v1）
D280000A    movz x10, #0          ; state[4] 收據 0
D280000D    movz x13, #0          ; state[7] 收據2 0
F90000C0    str  x0, [x6]         ; state[0]=題號 17
F90004C1    str  x1, [x6,#8]      ; state[1]=rbx
F90008C2    str  x2, [x6,#16]     ; state[2]=rcx
F9000CC3    str  x3, [x6,#24]     ; state[3]=rdx
F90010CA    str  x10,[x6,#32]     ; state[4]=收據 0
F90014CB    str  x11,[x6,#40]     ; state[5]=sp
F90018C4    str  x4, [x6,#48]     ; state[6]=rsi
F9001CCD    str  x13,[x6,#56]     ; state[7]=收據2 0
F90020CC    str  x12,[x6,#64]     ; state[8]=旗標
F90024C5    str  x5, [x6,#72]     ; state[9]=堆疊頂號
9100013F    mov  sp, x9           ; 還原 sp
D65F03C0    ret
