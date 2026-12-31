BITS 16
SECTION .text.start
global _start, print, emit
extern main, __bss_start, __bss_size, __init_begin, __init_end
_start:
    cld
    mov [saved_sp], sp
    movzx esp, sp
    and esp, -16
    push es
    push cs
    pop es
%ifdef POISON_BSS
    ; Test-only: ensure the real clear operates on nonzero bytes.
    mov di, __bss_start
    mov cx, __bss_size
    mov al, 0xA5
    rep stosb
%endif
    mov di, __bss_start
    mov cx, __bss_size
    xor al, al
    rep stosb
    pop es
    mov esi, __init_begin
.next_init:
    cmp esi, __init_end
    jae .done_init
    call dword [esi]
    add esi, 4
    jmp .next_init
.done_init:
    call dword main
    mov dx, 0xe9
    mov al, '!'
    out dx, al
    movzx esp, word [saved_sp]
    retf
print:
    push ebp
    mov ebp, esp
    push esi
    mov esi, [ss:ebp+8]
    mov ah, 1
    int 0x21
    pop esi
    pop ebp
    o32 ret
emit:
    push ebp
    mov ebp, esp
    mov dx, 0xe9
    mov al, [ss:ebp+8]
    out dx, al
    pop ebp
    o32 ret
global test_sys, test_timer, test_tasks, test_safe, test_full, test_esp, test_full_yield
test_sys:
    push ebx
    mov ebx, 0xA1B21234
    mov ah, 0
    int 0x23
    xor eax, eax
    cmp ebx, 0xA1B21234
    sete al
    pop ebx
    o32 ret
test_timer:
    push ebx
    push esi
    push es
    mov ax, 0x40
    mov es, ax
    mov esi, [es:0x6c]
    mov ebx, 0xC3D45678
    mov ecx, 50000000
.loop:
    dec ecx
    jnz .loop
    xor eax, eax
    cmp esi, [es:0x6c]
    je .done
    cmp ebx, 0xC3D45678
    sete al
.done:
    pop es
    pop esi
    pop ebx
    o32 ret
test_tasks:
    push ebx
    push esi
    mov si, childname
    mov ah, 0x11
    int 0x23
    jc .failed
    mov ebx, 0xA1B21234
    mov ah, 0x13
    int 0x23
    xor eax, eax
    cmp ebx, 0xA1B21234
    sete al
    jmp .done
.failed:
    xor eax, eax
.done:
    pop esi
    pop ebx
    o32 ret
test_full:
    pushad
    mov [saved_esp], esp
    mov eax, 0xA1B20000
    mov ebx, 0xB1B21234
    mov ecx, 0xC1C22345
    mov edx, 0xD1D23456
    mov esi, 0xE1E24567
    mov edi, 0xF1F25678
    mov ebp, 0xA2A36789
    int 0x23
    mov byte [full_result], 0
    cmp eax, 0xA1B20001
    jne .finish
    cmp ebx, 0xB1B21234
    jne .finish
    cmp ecx, 0xC1C22345
    jne .finish
    cmp edx, 0xD1D23456
    jne .finish
    cmp esi, 0xE1E24567
    jne .finish
    cmp edi, 0xF1F25678
    jne .finish
    cmp ebp, 0xA2A36789
    jne .finish
    cmp esp, [saved_esp]
    jne .finish
    mov byte [full_result], 1
.finish:
    popad
    movzx eax, byte [full_result]
    o32 ret
test_esp:
    push esi
    mov si, child2name
    mov ah, 0x11
    int 0x23
    jc .failed
    mov ah, 0x13
    int 0x23
    mov eax, esp
    shr eax, 16
    movzx esp, sp
    test eax, eax
    setnz al
    movzx eax, al
    jmp .done
.failed:
    xor eax, eax
.done:
    pop esi
    o32 ret
test_full_yield:
    pushad
    mov si, child3name
    mov ah, 0x11
    int 0x23
    jc .failed
    mov [saved_esp], esp
    mov eax, 0xA1B21234
    mov ebx, 0xB1B21234
    mov ecx, 0xC1C22345
    mov edx, 0xD1D23456
    mov esi, 0xE1E24567
    mov edi, 0xF1F25678
    mov ebp, 0xA2A36789
    pushad
    mov ah, 0x13
    int 0x23
    movzx esp, sp
    popad
    mov byte [full_result], 0
    cmp eax, 0xA1B21234
    jne .finish
    cmp ebx, 0xB1B21234
    jne .finish
    cmp ecx, 0xC1C22345
    jne .finish
    cmp edx, 0xD1D23456
    jne .finish
    cmp esi, 0xE1E24567
    jne .finish
    cmp edi, 0xF1F25678
    jne .finish
    cmp ebp, 0xA2A36789
    jne .finish
    cmp esp, [saved_esp]
    jne .finish
    mov byte [full_result], 1
    jmp .finish
.failed:
    mov byte [full_result], 0
.finish:
    popad
    movzx eax, byte [full_result]
    o32 ret
test_safe:
    push ebx
    mov ebx, 0xBEEF1234
    pushad
    mov ah, 0x13
    int 0x23
    popad
    xor eax, eax
    cmp ebx, 0xBEEF1234
    sete al
    pop ebx
    o32 ret
SECTION .data
saved_sp dw 0
saved_esp dd 0
full_result db 0
SECTION .rodata
childname db 'CHILD.PLE',0
child2name db 'CHILD2.PLE',0
child3name db 'CHILD3.PLE',0
