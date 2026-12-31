BITS 16
SECTION .text
global pros_write_text, pros_version
pros_write_text:
    push ebp
    mov ebp, esp
    pushad
    push ds
    push es
    push fs
    push gs
    sub esp, 256
    mov esi, [ss:ebp+8]
    mov ecx, [ss:ebp+12]
    mov eax, -1
    cmp esi, 0x10
    jb .done
    cmp esi, 0xffff
    ja .done
    mov edx, 0x10000
    sub edx, esi
    cmp ecx, edx
    ja .done
    mov eax, -2
    cmp ecx, 255
    ja .done
    mov edi, esp
    push cs
    pop es
    cld
    jecxz .terminate
.copy:
    a32 lodsb
    test al, al
    jz .bad_nul
    a32 stosb
    a32 loop .copy
.terminate:
    xor al, al
    a32 stosb
    mov esi, esp
    mov ah, 1
    int 0x21
    movzx esp, sp
    xor eax, eax
    jmp .done
.bad_nul:
    mov eax, -2
.done:
    cld
    add esp, 256
    pop gs
    pop fs
    pop es
    pop ds
    ; PUSHAD frame: EDI, ESI, EBP, saved ESP, EBX, EDX, ECX, EAX.
    mov [ss:esp+28], eax
    popad
    pop ebp
    o32 ret
pros_version:
    pushad
    push ds
    push es
    push fs
    push gs
    xor eax, eax
    int 0x23
    movzx esp, sp
    movzx eax, ax
    pop gs
    pop fs
    pop es
    pop ds
    mov [ss:esp+28], eax
    popad
    cld
    o32 ret
