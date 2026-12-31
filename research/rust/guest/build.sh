#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f elf32 crt.asm -o crt.o
clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -O1 -c main.c -o main.o
ld.lld -m elf_i386 --gc-sections -T link.ld --emit-relocs crt.o main.o ../target/x16/release/librustprobe.a -o test.elf
llvm-readelf -r -S test.elf > test.relocations.txt
objdump -dr -Mintel,i8086 test.elf > test.dis
llvm-objcopy -O binary test.elf test.bin
python3 pack.py test.bin TEST.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
