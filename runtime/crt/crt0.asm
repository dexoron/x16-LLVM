BITS 16
SECTION .text.start progbits alloc exec nowrite
global _start, pros_exit
extern pros_main, __bss_start, __bss_end, __init_array_start, __init_array_end, pros_finalize
_start:
    ; Native frame remains at SS:fffa; all private saves live above C stack.
    movzx esp, sp
    pushfd
    pushad
    push ds
    push es
    push fs
    push gs
    mov bp, sp
    push cs
    pop ds
    mov [native_sp], bp
    cld
    mov bx, cs
    mov dx, 0xe9
    mov al, '^'
    out dx, al
    mov cx, 4
.base_hex:
    rol bx, 4
    mov al, bl
    and al, 15
    add al, '0'
    cmp al, '9'
    jbe .base_digit
    add al, 7
.base_digit:
    out dx, al
    loop .base_hex
    mov al, '^'
    out dx, al
    ; Loader ES:SI points into kernel data; DS is the application segment.
    mov di, arguments
    mov cx, 255
.copy:
    test si, si
    jz .args_done
    mov al, [es:si]
    inc si
    test al, al
    jz .args_done
    mov [di], al
    inc di
    loop .copy
    ; Reject truncation instead of silently accepting a different command.
    cmp byte [es:si], 0
    jne .args_bad
.args_done:
    mov byte [di], 0
    push cs
    pop es
    mov di, __bss_start
    mov cx, __bss_end
    sub cx, di
%ifdef PROS_TEST_POISON_BSS
    push di
    push cx
    mov al, 0xa5
    rep stosb
    pop cx
    pop di
%endif
    xor ax, ax
    rep stosb
    mov dword [0xe000], 0x51ac0ffe
    and esp, -16
    mov esi, __init_array_start
    mov edi, __init_array_end
.next_init:
    cmp esi, edi
    jae .initialized
    call dword [esi]
    add esi, 4
    jmp .next_init
.initialized:
    sub esp, 16
    mov dword [ss:esp], arguments
    call dword pros_main
    jmp finish
.args_bad:
    mov dword [cs:0xe000], 0x51ac0ffe
    mov eax, -3
    jmp finish
pros_exit:
    mov eax, [ss:esp+4]
finish:
    mov ebx, eax
    and esp, -16
    call dword pros_finalize
    mov eax, ebx
    ; Debug-only result frame used by the harness. No native exit-status ABI.
    cmp dword [cs:0xe000], 0x51ac0ffe
    je .status
    mov eax, -4
.status:
    mov ebx, eax
    mov dx, 0xe9
    mov al, '~'
    out dx, al
    mov ecx, 8
.hex:
    rol ebx, 4
    mov al, bl
    and al, 15
    add al, '0'
    cmp al, '9'
    jbe .digit
    add al, 7
.digit:
    out dx, al
    loop .hex
    mov al, '~'
    out dx, al
    movzx esp, word [cs:native_sp]
    pop gs
    pop fs
    pop es
    pop ds
    popad
    popfd
    retf
SECTION .data
native_sp dw 0
arguments times 256 db 0
