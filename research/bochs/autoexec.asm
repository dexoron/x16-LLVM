BITS 16
ORG 0x8000
    push cs
    pop ds
    mov si,filename
    mov ah,0x10
    int 0x23
    jc .failed
    mov dx,0xe9
    mov al,'A'
    out dx,al
    ret
.failed:
    mov dx,0xe9
    mov al,'F'
    out dx,al
    ret
filename db 'TEST.PLE',0
