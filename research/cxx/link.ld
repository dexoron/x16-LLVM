OUTPUT_FORMAT(elf32-i386)
ENTRY(_start)
SECTIONS {
 . = 0;
 .text : { *(.text.start) *(.text*) }
 .rodata : { *(.rodata*) }
 .init_array : { __init_begin = .; KEEP(*(.init_array*)) __init_end = .; }
 .data : { *(.data*) }
 .bss : { __bss_start = .; *(.bss*) *(COMMON) __bss_end = .; }
 __bss_size = __bss_end - __bss_start;
 ASSERT(. < 0xE000, "image collides with reserved 8 KiB stack")
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
