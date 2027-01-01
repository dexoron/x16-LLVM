BITS 16
SECTION .text
global pros_heap_begin, pros_heap_end
extern __heap_begin, __heap_end
pros_heap_begin:
    mov eax, __heap_begin
    o32 ret
pros_heap_end:
    mov eax, __heap_end
    o32 ret
