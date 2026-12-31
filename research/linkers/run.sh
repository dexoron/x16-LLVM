#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=../converter
ld --version | head -1 > versions.txt
ld.lld --version >> versions.txt
if command -v mold >/dev/null 2>&1; then mold --version >> versions.txt; fi
llvm-ar rc libmain.a "$base/main.o"
llvm-ar t libmain.a > archive-members.txt
ld.lld -m elf_i386 -T "$base/link.ld" --emit-relocs "$base/crt.o" libmain.a -o lld.elf
llvm-readelf -h -r lld.elf > lld.txt
ld -m elf_i386 -T "$base/link.ld" --emit-relocs "$base/crt.o" libmain.a -o gnu.elf 2>gnu.log
llvm-readelf -h -r gnu.elf > gnu.txt
if command -v mold >/dev/null 2>&1; then
  if mold -m elf_i386 -T "$base/link.ld" --emit-relocs "$base/crt.o" libmain.a -o mold.elf >mold.log 2>&1; then
    llvm-readelf -h -r mold.elf > mold.txt
  fi
fi
