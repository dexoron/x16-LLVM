BITS 16
SECTION .text
global asm_caller, asm_callee
extern c_target
asm_callee:
    push ebp
    mov ebp, esp
    mov eax, [ss:ebp+8]
    imul eax, eax, 3
    add eax, [ss:ebp+12]
    pop ebp
    o32 ret
asm_caller:
    push ebp
    mov ebp,esp
    sub esp,8
    mov dword [ss:esp+4],5
    mov eax,[ss:ebp+8]
    mov [ss:esp],eax
    call dword c_target
    mov esp,ebp
    pop ebp
    o32 ret
global test_callee_saved
extern c_target
test_callee_saved:
    pushad
    mov ebx,0x11223344
    mov esi,0x22334455
    mov edi,0x33445566
    mov ebp,0x44556677
    sub esp,12
    mov dword [ss:esp],3
    mov dword [ss:esp+4],4
    call dword c_target
    add esp,12
    mov byte [cs:.result],0
    cmp ebx,0x11223344
    jne .done
    cmp esi,0x22334455
    jne .done
    cmp edi,0x33445566
    jne .done
    cmp ebp,0x44556677
    jne .done
    cmp eax,13
    jne .done
    mov byte [cs:.result],1
.done:
    popad
    movzx eax,byte [cs:.result]
    o32 ret
SECTION .data
.result db 0
SECTION .text
global asm_transform, asm_calls_transform
extern transform
asm_transform:
    push ebp
    mov ebp,esp
    mov eax,[ss:ebp+8]
    mov ecx,[ss:ebp+12]
    add ecx,[ss:ebp+24]
    mov [eax],ecx
    mov ecx,[ss:ebp+16]
    sub ecx,[ss:ebp+24]
    mov [eax+4],ecx
    mov ecx,[ss:ebp+20]
    add ecx,ecx
    mov [eax+8],ecx
    pop ebp
    o32 ret 4
asm_calls_transform:
    push ebp
    mov ebp,esp
    sub esp,20
    push dword 4
    push dword 7
    push dword 9
    push dword 2
    lea eax,[ebp-12]
    push eax
    call dword transform
    add esp,20
    xor eax,eax
    cmp dword [ss:ebp-12],6
    jne .done
    cmp dword [ss:ebp-8],5
    jne .done
    cmp dword [ss:ebp-4],14
    jne .done
    inc eax
.done:
    mov esp,ebp
    pop ebp
    o32 ret
