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
 .init_array ALIGN(4) : {
  __init_array_start = .;
  KEEP(*(SORT_BY_INIT_PRIORITY(.init_array.*))) KEEP(*(.init_array))
  __init_array_end = .;
 } :rw
 .data : { *(.data .data.*) } :rw
 .bss : {
   __bss_start = .;
   *(.bss .bss.*) *(COMMON)
   . = ALIGN(16);
   __bss_end = .;
   __heap_begin = .;
 } :rw
 __image_end = .;
 __heap_end = 0xDFF0;
 ASSERT(. <= 0xDFF0, "image collides with reserved stack")
 /DISCARD/ : { *(.eh_frame) *(.eh_frame.*) *(.comment) *(.note.GNU-stack) *(.llvm_addrsig) }
}
