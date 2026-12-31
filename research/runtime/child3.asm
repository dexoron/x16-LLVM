BITS 16
ORG 0
    mov eax, 0x11110000
    mov ebx, 0x22220000
    mov ecx, 0x33330000
    mov edx, 0x444400e9
    mov esi, 0x55550000
    mov edi, 0x66660000
    mov ebp, 0x77770000
    or esp, 0x12340000
    mov al, 'E'
    out dx, al
    mov ah, 0x13
    int 0x23
    mov ah, 0x12
    int 0x23
    hlt
