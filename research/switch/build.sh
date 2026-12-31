#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f elf32 crt.asm -o crt.o
nasm -f elf32 probe.asm -o probe.o
clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -O1 -c main.c -o main.o
ld.lld -m elf_i386 -T link.ld crt.o probe.o main.o -o test.elf
llvm-objcopy -O binary test.elf test.bin
python3 pack.py test.bin TEST.PLE
for file in child key; do nasm -f bin "$file.asm" -o "$file.bin"; python3 pack.py "$file.bin" "$file.PLE"; done
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
mcopy -o -i test.img child.PLE ::/CHILD.PLE
mcopy -o -i test.img key.PLE ::/KEY.PLE
