#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f elf32 crt.asm -o crt.o
clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -O1 -c main.c -o main.o
ld.lld -m elf_i386 -T link.ld --emit-relocs crt.o main.o -o test.elf
llvm-readelf -h -S -r test.elf > test.relocations.txt
python3 elf_to_ple.py test.elf TEST.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
