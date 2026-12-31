BITS 16
ORG 0
    cli
    xor ax,ax
    mov es,ax
    mov word [es:0x0d*4],gp
    mov [es:0x0d*4+2],cs
    mov edi,0xffff
    a32 mov al,[ds:edi]
    mov dx,0xe9
    mov al,'V'
    out dx,al
    mov ax,ds
    add ax,0x1000
    mov es,ax
    mov byte [es:0],0x5a
    mov edi,0x10000
    mov dx,0xe9
    mov al,'H'
    out dx,al
.hold:
    hlt
    jmp .hold
    cmp al,0x5a
    jne .mismatch
    mov al,'M'
    jmp .record
.mismatch:
    mov al,'N'
.record:
    mov dx,0xe9
    out dx,al
    mov dx,0xf4
    mov al,1
    out dx,al
    hlt
gp:
    mov dx,0xe9
    mov al,'G'
    out dx,al
    mov dx,0xf4
    mov al,2
    out dx,al
    hlt
