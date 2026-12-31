#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm ${NASM_DEFINES:-} -f elf32 crt.asm -o crt.o
clang -target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables "${OPT:--O0}" -c main.c -o main.o
ld.lld -m elf_i386 -T link.ld --emit-relocs crt.o main.o -o test.elf
llvm-readelf -r -S test.elf > test.relocations.txt
objdump -dr -Mintel,i8086 test.elf > test.dis
llvm-objcopy -O binary test.elf test.bin
python3 pack.py test.bin TEST.PLE
nasm -f bin child.asm -o child.bin
python3 pack.py child.bin CHILD.PLE
nasm -f bin child2.asm -o child2.bin
python3 pack.py child2.bin CHILD2.PLE
nasm -f bin child3.asm -o child3.bin
python3 pack.py child3.bin CHILD3.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
mcopy -o -i test.img CHILD.PLE ::/CHILD.PLE
mcopy -o -i test.img CHILD2.PLE ::/CHILD2.PLE
mcopy -o -i test.img CHILD3.PLE ::/CHILD3.PLE
clang -target i386-unknown-none-elf -m16 -march=i386 -mno-sse -mno-mmx -msoft-float -ffreestanding -fno-pic -O1 -S soft.c -o soft.s

clang -target i386-unknown-none-elf -m16 -march=i386 -mno-sse -mno-mmx -msoft-float -mno-80387 -ffreestanding -fno-pic -O1 -S soft.c -o soft-no387.s
nasm -f elf32 limit.asm -o limit.o
ld.lld -m elf_i386 -T limit-ok.ld limit.o -o limit-ok.elf 2>limit-ok.log
if ld.lld -m elf_i386 -T limit-bad.ld limit.o -o limit-bad.elf 2>limit-bad.log; then
  echo 'ERROR: out-of-range R_386_16 unexpectedly linked' >&2
  exit 1
fi
