BITS 16
SECTION .text
global irq_probe
irq_probe:
    push ebx
    push es
    xor ax,ax
    mov es,ax
    cli
    mov ax,[es:0x08*4]
    mov [oldip],ax
    mov ax,[es:0x08*4+2]
    mov [oldcs],ax
    mov word [es:0x08*4],hook
    mov [es:0x08*4+2],cs
    mov byte [hits],0
    sti
    mov ebx,0x11223344
    mov ecx,50000000
.wait:
    dec ecx
    jnz .wait
    cli
    xor ax,ax
    mov es,ax
    mov ax,[oldip]
    mov [es:0x08*4],ax
    mov ax,[oldcs]
    mov [es:0x08*4+2],ax
    sti
    xor eax,eax
    cmp byte [hits],0
    je .done
    cmp ebx,0x99883344
    sete al
.done:
    pop es
    pop ebx
    o32 ret
hook:
    inc byte [cs:hits]
    and ebx,0x0000ffff
    or ebx,0x99880000
    jmp far [cs:oldip]
SECTION .data
oldip dw 0
oldcs dw 0
hits db 0
