BITS 16
ORG 0
    mov dx,0xe9
    mov al,'C'
    out dx,al
    pcmpeqd mm0,mm0
    movups xmm0,[cs:ones]
    mov ah,0x13
    int 0x23
    emms
    retf
ones times 4 dd 0xffffffff
