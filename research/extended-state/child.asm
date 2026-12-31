BITS 16
ORG 0
    mov dx,0xe9
    mov al,'C'
    out dx,al
    mov ax,0x3333
    mov fs,ax
    mov ax,0x4444
    mov gs,ax
    fninit
    fld1
    mov ah,0x13
    int 0x23
    retf
