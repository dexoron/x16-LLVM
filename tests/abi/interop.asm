; Reviewed test adapter: C -> NASM -> independently compiled C and SDK services.
BITS 16
SECTION .text
global asm_check, asm_arguments
extern c_target, pros_version, pros_write_text
asm_arguments:
    mov eax, [ss:esp+4]
    imul eax, eax, 3
    add eax, [ss:esp+8]
    o32 ret
asm_check:
    pushad
    push es
    push fs
    push gs
    ; Entry=12 mod16, minus 32 minus 6 => 6; subtract 22 => 0 mod16.
    sub esp, 22
    mov eax, esp
    test eax, 15
    jnz .failed
    mov dword [ss:esp], 3
    mov dword [ss:esp+4], 4
    mov [ss:esp+8], esp
    mov ebx, 0x11223344
    mov esi, 0x22334455
    mov edi, 0x33445566
    mov ebp, 0x44556677
    mov ax, 0x1111
    mov fs, ax
    mov ax, 0x2222
    mov gs, ax
    mov ax, 0x3333
    mov es, ax
    call dword c_target
    cmp eax, 13
    jne .failed
    call dword pros_version
    cmp eax, 1
    jne .failed
    mov dword [ss:esp], empty
    mov dword [ss:esp+4], 0
    call dword pros_write_text
    test eax, eax
    jnz .failed
    cmp ebx, 0x11223344
    jne .failed
    cmp esi, 0x22334455
    jne .failed
    cmp edi, 0x33445566
    jne .failed
    cmp ebp, 0x44556677
    jne .failed
    cmp esp, [ss:esp+8]
    jne .failed
    mov ax, fs
    cmp ax, 0x1111
    jne .failed
    mov ax, gs
    cmp ax, 0x2222
    jne .failed
    mov ax, es
    cmp ax, 0x3333
    jne .failed
    pushf
    pop ax
    test ax, 0x400
    jnz .failed
    xor eax, eax
    jmp .done
.failed:
    mov eax, 1
.done:
    add esp, 22
    pop gs
    pop fs
    pop es
    mov [ss:esp+28], eax
    popad
    o32 ret
SECTION .rodata
empty db 0
