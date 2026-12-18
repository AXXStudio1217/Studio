    mov $17,   %rax      # 題 17
    mov $2,    %rbx      # 回答
    mov $3,    %rcx      # 改寫：e_t≥0 是耦合單調；B 住 4 格自動機
    mov $1,    %rdx      # 未解 1（1725）
    mov $1724, %rsi      # 收據：1724 已處理
    mov $7,    %r10
    cmp  %r10, %r15      # c_j <= 7 開 horizon（首擊）
    ja   .pre_hit        # 還沒到 j，繼續等
    mov  $3,   %r10      # σ 三個發射：HL／H0／L0
    imul %r15, %r10      # v_init 依 c_j 落 B/C/D 取一
.pre_hit:
    push $1725           # 新卡：起始狀態一般化的邊界泛函
