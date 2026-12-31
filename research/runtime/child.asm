BITS 16
ORG 0
    mov ebx, 0xDEAD5678
    mov dx, 0xE9
    mov al, 'C'
    out dx, al
    mov ah, 0x13
    int 0x23
    mov ah, 0x12
    int 0x23
    hlt
