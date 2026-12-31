#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f elf32 crt.asm -o crt.o
nasm -f elf32 irq.asm -o irq.o
clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -O1 -c main.c -o main.o
ld.lld -m elf_i386 -T link.ld --emit-relocs crt.o irq.o main.o -o test.elf
llvm-objcopy -O binary test.elf test.bin
python3 pack.py test.bin TEST.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
