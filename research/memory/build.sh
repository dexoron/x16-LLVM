#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f elf32 crt.asm -o crt.o
for f in main mem; do clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-builtin -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -O2 -c "$f.c" -o "$f.o"; done
ld.lld -m elf_i386 -T link.ld crt.o main.o mem.o -o test.elf
llvm-objcopy -O binary test.elf test.bin
python3 pack.py test.bin TEST.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
