#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=../../third_party/llvm-project/compiler-rt/lib/builtins
flags="-target i386-unknown-none-elf -m16 -march=i386 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables"
nasm -f elf32 crt.asm -o crt.o
nasm -f elf32 interop.asm -o interop.o
clang $flags ${EXTRA_FLAGS:-} "${OPT:--O0}" -c main.c -o main.o
clang $flags ${EXTRA_FLAGS:-} "${OPT:--O0}" -c aggregate.c -o aggregate.o
for f in divdi3 moddi3 udivdi3 umoddi3 udivmoddi4; do clang $flags -O2 -c "$root/$f.c" -o "$f.o"; done
soft="$flags -mno-sse -mno-mmx -msoft-float -mno-80387"
clang $soft -O1 -c float.c -o float.o
for f in addsf3 divdf3 floatsisf fixdfsi extendsfdf2 truncdfsf2 comparesf2 fp_mode; do clang $soft -O2 -c "$root/$f.c" -o "fp_$f.o"; done
ld.lld -m elf_i386 -T link.ld --emit-relocs crt.o interop.o main.o aggregate.o divdi3.o moddi3.o udivdi3.o umoddi3.o udivmoddi4.o float.o fp_addsf3.o fp_divdf3.o fp_floatsisf.o fp_fixdfsi.o fp_extendsfdf2.o fp_truncdfsf2.o fp_comparesf2.o fp_fp_mode.o -o test.elf
llvm-readelf -r -S test.elf > test.relocations.txt
objdump -dr -Mintel,i8086 test.elf > test.dis
llvm-objcopy -O binary test.elf test.bin
python3 pack.py test.bin TEST.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
