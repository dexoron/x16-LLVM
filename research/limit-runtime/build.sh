#!/bin/sh
set -eu
cd "$(dirname "$0")"
nasm -f bin test.asm -o test.bin
python3 pack.py test.bin TEST.PLE
cp base.img test.img
mcopy -o -i test.img TEST.PLE ::/TEST.PLE
if [ "${XMS_OFF:-0}" = 1 ]; then
  printf OFF > xms-off.cfg
  mcopy -o -i test.img xms-off.cfg ::/CONF.DIR/XMS.CFG
fi
