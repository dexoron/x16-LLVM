BITS 16
ORG 0
    mov dx,0xe9
    mov al,'Q'
    out dx,al
    mov ebx,0xBEEF4321
    or esp,0x23450000
    mov cx,0x1e61
    mov ah,5
    int 0x16
    mov ah,0x13
    int 0x23
    retf
