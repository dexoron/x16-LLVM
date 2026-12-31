BITS 16
ORG 0
    mov dx,0xe9
    mov al,'p'
    out dx,al
    mov bx,cs
    mov cx,4
.hex:
    rol bx,4
    mov al,bl
    and al,15
    add al,'0'
    cmp al,'9'
    jbe .out
    add al,7
.out:
    out dx,al
    loop .hex
    push cs
    pop ds
    mov si,filename
    mov ah,0x11
    int 0x23
    jc .failed
    mov ah,0x13
    int 0x23
    mov dx,0xe9
    mov al,'@'
    out dx,al
    retf
.failed:
    mov dx,0xe9
    mov al,'F'
    out dx,al
    retf
filename db 'CHILD.PLE',0
