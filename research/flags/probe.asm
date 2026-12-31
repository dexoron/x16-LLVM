BITS 16
SECTION .text
global flags_probe, yield_flags
flags_probe:
    push ebx
    std
    stc
    mov ah,0
    int 0x23
    pushf
    pop bx
    cld
    xor eax,eax
    test bx,0x0400
    jz .done
    test bx,1
    jnz .done
    inc eax
.done:
    pop ebx
    o32 ret
yield_flags:
    push ebx
    push esi
    mov si,filename
    mov ah,0x11
    int 0x23
    jc .failed
    pushad
    std
    mov ah,0x13
    int 0x23
    pushf
    pop word [cs:flag_value]
    cld
    movzx esp,sp
    popad
    xor eax,eax
    test word [cs:flag_value],0x0400
    jz .done
    inc eax
    jmp .done
.failed:
    xor eax,eax
.done:
    pop esi
    pop ebx
    o32 ret
SECTION .data
filename db 'CHILD.PLE',0
flag_value dw 0
