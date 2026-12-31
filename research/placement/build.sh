#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f elf32 crt.asm -o crt.o
nasm -f elf32 segment.asm -o segment.o
clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -O2 -c child.c -o child.o
ld.lld -m elf_i386 -T link.ld --emit-relocs crt.o segment.o child.o -o child.elf
python3 ../converter/elf_to_ple.py child.elf CHILD.PLE
nasm -f bin parent.asm -o parent.bin
python3 pack.py parent.bin TEST.PLE
cp base.img test.img
mcopy -o -i test.img CHILD.PLE ::/CHILD.PLE
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
