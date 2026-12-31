; Independent real-mode segment-limit regression, not an x16-PRos application.
BITS 16
ORG 0x7c00
    jmp 0:start
start:
    cli
    xor ax, ax
    mov ss, ax
    mov sp, 0x7c00
    mov es, ax
    mov word [es:0x0d*4], gp
    mov word [es:0x0d*4+2], 0
    mov ax, 0x1000
    mov ds, ax
    mov edi, 0xffff
    a32 mov al, [ds:edi]
    mov dx, 0xe9
    mov al, 'V'
    out dx, al
    mov edi, 0x10000
    a32 mov al, [ds:edi]
    mov al, 'N'
    out dx, al
    jmp halt
gp:
    mov dx, 0xe9
    mov al, 'G'
    out dx, al
halt:
    cli
    hlt
    jmp halt
    times 510-($-$$) db 0
    dw 0xaa55
