; Restricted Rust inbound ABI may align to 4. Every outgoing C call aligns to 16.
BITS 16
SECTION .text
global pros_rust_exit, pros_rust_write_text, pros_rust_call_i32
extern pros_exit, pros_write_text
pros_rust_exit:
    push ebp
    mov ebp, esp
    and esp, -16
    sub esp, 16
    mov eax, [ss:ebp+8]
    mov [ss:esp], eax
    call dword pros_exit
pros_rust_write_text:
    push ebp
    mov ebp, esp
    and esp, -16
    sub esp, 16
    mov eax, [ss:ebp+8]
    mov [ss:esp], eax
    mov eax, [ss:ebp+12]
    mov [ss:esp+4], eax
    call dword pros_write_text
    mov esp, ebp
    pop ebp
    o32 ret
pros_rust_call_i32:
    push ebp
    mov ebp, esp
    and esp, -16
    sub esp, 16
    mov eax, [ss:ebp+12]
    mov [ss:esp], eax
    mov eax, [ss:ebp+8]
    call dword eax
    mov esp, ebp
    pop ebp
    o32 ret
extern memcpy, memmove, memset, memcmp
%macro memory_bridge 2
 global %1
 %1:
    push ebp
    mov ebp, esp
    and esp, -16
    sub esp, 16
    mov eax, [ss:ebp+8]
    mov [ss:esp], eax
    mov eax, [ss:ebp+12]
    mov [ss:esp+4], eax
    mov eax, [ss:ebp+16]
    mov [ss:esp+8], eax
    call dword %2
    mov esp, ebp
    pop ebp
    o32 ret
%endmacro
memory_bridge pros_rust_memcpy, memcpy
memory_bridge pros_rust_memmove, memmove
memory_bridge pros_rust_memset, memset
memory_bridge pros_rust_memcmp, memcmp
