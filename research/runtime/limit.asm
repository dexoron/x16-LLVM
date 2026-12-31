BITS 16
section .text
global _start
extern item
_start: mov ax, [item]
ret
section .data
global item
item: dw 0
