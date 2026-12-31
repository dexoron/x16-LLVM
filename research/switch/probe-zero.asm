BITS 16
SECTION .text
global sleep_probe, foreground_probe, key_probe
%macro begin 0
    push ebx
    push esi
%endmacro
%macro finish 0
    pop esi
    pop ebx
    o32 ret
%endmacro
%macro evaluate 0
    xor eax,eax
    cmp ebx,0xA1B21234
    sete al
    jmp %%done
.failed:
    xor eax,eax
%%done:
    finish
%endmacro
sleep_probe:
    begin
    mov si,child
    mov ah,0x11
    int 0x23
    jc .failed
    mov ebx,0xA1B21234
    pushad
    xor cx,cx
    mov ah,0x14
    int 0x23
    movzx esp,sp
    popad
    evaluate
foreground_probe:
    begin
    mov si,child
    mov ebx,0xA1B21234
    pushad
    mov ah,0x10
    int 0x23
    mov [cs:carry_result],byte 0
    jnc .fg_ok
    mov [cs:carry_result],byte 1
.fg_ok:
    movzx esp,sp
    popad
    cmp byte [cs:carry_result],0
    jne .failed
    evaluate
key_probe:
    begin
    mov si,keychild
    mov ah,0x11
    int 0x23
    jc .failed
    mov ebx,0xA1B21234
    pushad
    mov ah,0x16
    int 0x23
    mov [cs:key_result],ax
    movzx esp,sp
    popad
    cmp word [cs:key_result],0x1e61
    jne .failed
    evaluate
SECTION .data
child db 'CHILD.PLE',0
keychild db 'KEY.PLE',0
key_result dw 0
carry_result db 0
