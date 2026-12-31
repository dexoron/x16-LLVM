#!/bin/sh
set -eu
cd "$(dirname "$0")"
for opt in O1 O2 O3 Os Oz; do
  OPT="-$opt" ./build.sh
  timeout 45s ./qemu.py > "matrix-$opt.log" 2>&1
  cp debug.log "matrix-$opt.markers"
done
for mode in full thin; do
  if [ "$mode" = full ]; then lto=-flto; else lto=-flto=thin; fi
  OPT=-O2 EXTRA_FLAGS="$lto" ./build.sh
  timeout 45s ./qemu.py > "matrix-lto-$mode.log" 2>&1
  cp debug.log "matrix-lto-$mode.markers"
done
