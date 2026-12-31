BITS 16
ORG 0
    or esp, 0x12340000
    mov dx, 0xe9
    mov al, 'D'
    out dx, al
    mov ah, 0x13
    int 0x23
    mov ah, 0x12
    int 0x23
    hlt
