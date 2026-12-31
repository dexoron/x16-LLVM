#!/usr/bin/env python3
"""Bochs i386 must fault at offset 0x10000 after reading 0xffff."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from pros_sdk.common import record, run

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bochs',type=Path,required=True)
    a=p.parse_args()
    exe=a.bochs.resolve()
    config=exe.parent/'config.h'
    if not re.search(r'^#define BX_CPU_LEVEL 3\s*$',config.read_text(),re.M):
        raise SystemExit('requires CPU-level-3 Bochs build')
    out=ROOT/'test-results/boundary-bochs'
    out.mkdir(parents=True,exist_ok=True)
    boot=out/'boundary.bin'
    run(['nasm','-f','bin',ROOT/'tests/harness/boundary.asm','-o',boot])
    image=out/'boundary.img'
    image.write_bytes(boot.read_bytes()+bytes(1474560-512))
    firmware=ROOT/'research/bochs/source/bochs/bios/BIOS-bochs-legacy'
    conf=out/'bochsrc'
    conf.write_text(f'''megs: 16
romimage: file={firmware}
vgaromimage: file=/usr/share/qemu/vgabios-stdvga.bin
floppya: 1_44={image}, status=inserted
boot: floppy
display_library: nogui
port_e9_hack: enabled=1
log: {out/'bochs.log'}
panic: action=report
error: action=report
info: action=report
debug: action=ignore
pci: enabled=0
''')
    log=out/'stdout.log'
    with log.open('wb') as stdout,(out/'stderr.log').open('wb') as stderr:
        process=subprocess.Popen([str(exe),'-q','-f',str(conf)],stdout=stdout,stderr=stderr,cwd=out)
        try:
            deadline=time.monotonic()+15
            while time.monotonic()<deadline:
                data=log.read_bytes()
                if data.endswith((b'VG',b'VN')) or process.poll() is not None: break
                time.sleep(.05)
        finally:
            process.terminate()
            try: process.wait(timeout=3)
            except subprocess.TimeoutExpired: process.kill(); process.wait()
    result={'result':'pass' if data.endswith(b'VG') else 'fail','debug':data.decode(errors='replace'),
            'emulator':record(exe),'cpu_config':record(config),'firmware':record(firmware),
            'boot_source':record(ROOT/'tests/harness/boundary.asm')}
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['result'],repr(data[-2:]))
    sys.exit(0 if result['result']=='pass' else 1)
