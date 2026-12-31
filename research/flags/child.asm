BITS 16
ORG 0
    mov dx,0xe9
    mov al,'C'
    out dx,al
    cld
    retf
