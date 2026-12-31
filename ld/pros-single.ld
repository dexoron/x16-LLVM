OUTPUT_FORMAT(elf32-i386)
ENTRY(_start)
PHDRS {
 code PT_LOAD FLAGS(5);
 ro PT_LOAD FLAGS(4);
 rw PT_LOAD FLAGS(6);
}
SECTIONS {
 . = 0x10;
 .text : { KEEP(*(.text.start)) *(.text .text.*) } :code
 .rodata : { *(.rodata .rodata.*) } :ro
 .data : { *(.data .data.*) } :rw
 .bss : {
   __bss_start = .;
   *(.bss .bss.*) *(COMMON)
   __bss_end = .;
 } :rw
 __image_end = .;
 ASSERT(. <= 0xE000, "image collides with reserved stack")
 /DISCARD/ : { *(.comment) *(.note.GNU-stack) *(.llvm_addrsig) }
}
