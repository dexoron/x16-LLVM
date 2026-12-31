BITS 16
ORG 0x8000
    push cs
    pop ds
    mov [native_sp], sp
    mov dx, 0xe9
    mov al, '@'
    out dx, al
    mov al, 'R'
    out dx, al
    mov al, '@'
    out dx, al
    mov si, filename
    mov ah, 0x10
    int 0x23
    jc failed
    cmp sp, [native_sp]
    jne failed
    mov dx, 0xe9
    mov al, '@'
    out dx, al
    mov al, 'A'
    out dx, al
    mov al, '@'
    out dx, al
    ; Native fixture, disposable VM only: reserve a block to force a new base.
    mov bx, 8192
    mov ah, 1
    int 0x23
    jc failed
    mov si, filename
    mov ah, 0x10
    int 0x23
    jc failed
    cmp sp, [native_sp]
    jne failed
    mov dx, 0xe9
    mov al, '@'
    out dx, al
    mov al, 'D'
    out dx, al
    mov al, '@'
    out dx, al
    ret
failed:
    mov dx, 0xe9
    mov al, '@'
    out dx, al
    mov al, 'F'
    out dx, al
    mov al, '@'
    out dx, al
    ret
native_sp dw 0
filename db 'TEST.PLE',0
