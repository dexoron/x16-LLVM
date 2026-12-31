BITS 16
SECTION .text
global code_segment
code_segment:
    xor eax,eax
    mov ax,cs
    o32 ret
