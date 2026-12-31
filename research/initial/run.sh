#!/bin/sh
set -eu
cd "$(dirname "$0")"
clang --version > versions.txt
ld.lld --version >> versions.txt
clang -target i386-unknown-none-elf -m16 -ffreestanding -fno-pic -fno-stack-protector -O0 -S -emit-llvm probe.c -o probe.ll
clang -target i386-unknown-none-elf -m16 -ffreestanding -fno-pic -fno-stack-protector -O0 -S probe.c -o probe.s
clang -target i386-unknown-none-elf -m16 -ffreestanding -fno-pic -fno-stack-protector -O0 -c probe.c -o probe.o
objdump -dr -Mintel,i8086 probe.o > probe.dis
llvm-readelf -h -r probe.o > probe.elf.txt
ld.lld -m elf_i386 -T layout.ld --emit-relocs probe.o -o probe.elf
llvm-readelf -h -S -r probe.elf > probe.linked.txt
