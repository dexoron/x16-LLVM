OUTPUT_FORMAT(elf32-i386)
SECTIONS { . = 0; .text : { *(.text) } . = 0xfffe; .data : { *(.data) } }
