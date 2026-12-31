#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f bin inspect.asm -o inspect.bin
python3 pack.py inspect.bin TEST.PLE
cp base.img test.img
printf OFF > xms-off.cfg
mcopy -o -i test.img xms-off.cfg ::/CONF.DIR/XMS.CFG
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
timeout 40s python3 qemu.py
