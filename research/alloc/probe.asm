BITS 16
SECTION .text
global alloc_probe
alloc_probe:
    push ebx
    mov bx,32
    mov ah,1
    int 0x23
    jc .bad
    cmp ax,0x3000
    jb .bad
    mov ah,2
    int 0x23
    jnc .bad
    mov eax,1
    pop ebx
    o32 ret
.bad:
    xor eax,eax
    pop ebx
    o32 ret
