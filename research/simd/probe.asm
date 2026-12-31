BITS 16
SECTION .text
global simd_probe
simd_probe:
    push ebx
    push esi
    mov si,filename
    mov ah,0x11
    int 0x23
    jc .failed
    mov eax,cr0
    mov [old_cr0],eax
    and eax,0xfffffff3
    mov cr0,eax
    mov eax,cr4
    mov [old_cr4],eax
    or eax,0x200
    mov cr4,eax
    fxsave [saved_state]
    xorps xmm0,xmm0
    pxor mm0,mm0
    pushad
    mov ah,0x13
    int 0x23
    movzx esp,sp
    popad
    movups [simd_result],xmm0
    movq [simd_result+16],mm0
    mov byte [ok],0
    cmp dword [simd_result],0xffffffff
    jne .restore
    cmp dword [simd_result+4],0xffffffff
    jne .restore
    cmp dword [simd_result+8],0xffffffff
    jne .restore
    cmp dword [simd_result+12],0xffffffff
    jne .restore
    cmp dword [simd_result+16],0xffffffff
    jne .restore
    cmp dword [simd_result+20],0xffffffff
    jne .restore
    mov byte [ok],1
.restore:
    emms
    fxrstor [saved_state]
    mov eax,[old_cr4]
    mov cr4,eax
    mov eax,[old_cr0]
    mov cr0,eax
    movzx eax,byte [ok]
    jmp .done
.failed:
    xor eax,eax
.done:
    pop esi
    pop ebx
    o32 ret
SECTION .data
filename db 'CHILD.PLE',0
ok db 0
old_cr0 dd 0
old_cr4 dd 0
SECTION .bss
align 16
saved_state resb 512
simd_result resb 24
