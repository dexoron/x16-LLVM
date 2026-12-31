#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f bin boundary.asm -o boundary.bin
truncate -s 1474560 boundary.img
dd if=boundary.bin of=boundary.img conv=notrunc status=none
mkdir -p run
cp boundary.img run/boundary.img
cp bochsrc run/bochsrc
cd run
set +e
timeout 15s ../${BOCHS_BUILD:-build}/bochs -q -f bochsrc >../result.stdout 2>../result.stderr
code=$?
set -e
printf 'Bochs exit code: %s\n' "$code"
cat ../result.stdout
[ "$code" -eq 124 ] && [ "$(tail -c 2 ../result.stdout)" = VG ]
