BITS 16
ORG 0x7c00
    jmp 0:start
start:
    cli
    xor ax,ax
    mov ss,ax
    mov sp,0x7c00
    mov es,ax
    mov word [es:0x0d*4],gp
    mov word [es:0x0d*4+2],0
    mov ax,0x1000
    mov ds,ax
    mov ax,0x2000
    mov es,ax
    mov byte [es:0],0x5a
    mov edi,0xffff
    a32 mov al,[ds:edi]
    mov dx,0xe9
    mov al,'V'
    out dx,al
    mov edi,0x10000
    a32 mov al,[ds:edi]
    cmp al,0x5a
    jne .mismatch
    mov al,'M'
    jmp .record
.mismatch:
    mov al,'N'
.record:
    mov dx,0xe9
    out dx,al
    jmp halt_loop
gp:
    mov dx,0xe9
    mov al,'G'
    out dx,al
halt_loop:
    cli
    hlt
    jmp halt_loop
    times 510-($-$$) db 0
    dw 0xaa55
