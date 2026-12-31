#!/bin/sh
set -eu
cd "$(dirname "$0")"
here=$(pwd)
os=../../../x16-PRos
(cd "$os" && nasm -f bin -d NO_LOGO_DISPLAY src/kernel/kernel.asm -o "$here/KERNEL.BIN")
[ "$(wc -c < KERNEL.BIN)" -le 62464 ]
nasm -f bin autoexec.asm -o AUTOEXEC.BIN
cp ../runtime/base.img os.img
printf OFF > xms-off.cfg
mcopy -o -i os.img xms-off.cfg ::/CONF.DIR/XMS.CFG
mcopy -o -i os.img KERNEL.BIN ::/KERNEL.BIN
mcopy -o -i os.img AUTOEXEC.BIN ::/AUTOEXEC.BIN
mcopy -o -i os.img ../converter/TEST.PLE ::/TEST.PLE
