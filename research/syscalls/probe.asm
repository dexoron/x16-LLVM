BITS 16
SECTION .text
global capture_output, capture_fs, capture_video, capture_key
%macro capture 3
%1:
    pushad
    push ds
    push es
    push fs
    push gs
    mov ax,0x1111
    mov fs,ax
    mov ax,0x2222
    mov gs,ax
    mov eax,%3
    mov ebx,0xB1B21234
    mov ecx,0xC1C22345
    mov edx,0xD1D23456
    mov esi,0x56780000
    mov si,filename
    mov [cs:before_si],esi
    mov edi,0xF1F25678
    mov ebp,0xA2A36789
    mov [cs:before_sp],esp
    stc
    int %2
    pushf
    pop word [cs:after_flags]
    mov [cs:after_eax],eax
    mov [cs:after_ebx],ebx
    mov [cs:after_ecx],ecx
    mov [cs:after_edx],edx
    mov [cs:after_esi],esi
    mov [cs:after_edi],edi
    mov [cs:after_ebp],ebp
    mov [cs:after_esp],esp
    mov ax,fs
    mov [cs:after_fs],ax
    mov ax,gs
    mov [cs:after_gs],ax
    mov ax,ds
    mov [cs:after_ds],ax
    mov ax,es
    mov [cs:after_es],ax
    mov ax,ss
    mov [cs:after_ss],ax
    mov ax,cs
    mov [cs:after_cs],ax
    pop gs
    pop fs
    pop es
    pop ds
    popad
    mov eax,snapshot
    o32 ret
%endmacro
capture capture_output,0x21,0xA1B205A5
capture capture_fs,0x22,0xA1B204A5
capture capture_video,0x10,0xA1B20FA5
capture capture_key,0x16,0xA1B201A5
SECTION .data
filename db 'MISSING.ZZZ',0
snapshot:
before_si dd 0
before_sp dd 0
after_eax dd 0
after_ebx dd 0
after_ecx dd 0
after_edx dd 0
after_esi dd 0
after_edi dd 0
after_ebp dd 0
after_esp dd 0
after_flags dw 0
after_fs dw 0
after_gs dw 0
after_ds dw 0
after_es dw 0
after_ss dw 0
after_cs dw 0
