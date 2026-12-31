BITS 16
ORG 0
    mov dx,0xe9
    mov al,'C'
    out dx,al
    mov ebx,0xDEAD5678
    or esp,0x12340000
    retf
