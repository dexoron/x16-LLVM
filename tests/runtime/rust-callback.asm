BITS 16
SECTION .text
global callback_alignment
callback_alignment:
    mov eax, esp
    and eax, 15
    cmp eax, 12
    jne .bad
    mov eax, [ss:esp+4]
    imul eax, eax, 5
    o32 ret
.bad:
    mov eax, -1
    o32 ret
