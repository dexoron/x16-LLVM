BITS 16
SECTION .text
global state_probe
state_probe:
    push ebx
    push esi
    push fs
    push gs
    mov si,filename
    mov ah,0x11
    int 0x23
    jc .failed
    mov ax,0x1111
    mov fs,ax
    mov ax,0x2222
    mov gs,ax
    fninit
    fldz
    pushad
    mov ah,0x13
    int 0x23
    movzx esp,sp
    popad
    mov ax,fs
    cmp ax,0x3333
    jne .failed_fp
    mov ax,gs
    cmp ax,0x4444
    jne .failed_fp
    fstp qword [x87_value]
    cmp dword [x87_value],0
    jne .failed_fp
    cmp dword [x87_value+4],0x3ff00000
    jne .failed_fp
    mov eax,1
    jmp .done
.failed_fp:
    fninit
.failed:
    xor eax,eax
.done:
    fninit
    pop gs
    pop fs
    pop esi
    pop ebx
    o32 ret
SECTION .data
filename db 'CHILD.PLE',0
x87_value dq 0
SECTION .text
global state_safe_probe
state_safe_probe:
    push ebx
    push esi
    push fs
    push gs
    mov si,filename
    mov ah,0x11
    int 0x23
    jc .failed
    mov ax,0x1111
    mov fs,ax
    mov ax,0x2222
    mov gs,ax
    fninit
    fldz
    fnsave [fp_state]
    fwait
    push fs
    push gs
    pushad
    mov ah,0x13
    int 0x23
    movzx esp,sp
    popad
    pop gs
    pop fs
    frstor [fp_state]
    mov ax,fs
    cmp ax,0x1111
    jne .failed_fp
    mov ax,gs
    cmp ax,0x2222
    jne .failed_fp
    fstp qword [x87_value]
    cmp dword [x87_value],0
    jne .failed_fp
    cmp dword [x87_value+4],0
    jne .failed_fp
    mov eax,1
    jmp .done
.failed_fp:
    fninit
.failed:
    xor eax,eax
.done:
    fninit
    pop gs
    pop fs
    pop esi
    pop ebx
    o32 ret
SECTION .bss
fp_state resb 108
