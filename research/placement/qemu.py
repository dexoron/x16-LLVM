#!/usr/bin/env python3
import json, os, socket, subprocess, time
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sock='qmp.sock'
try: os.unlink(sock)
except FileNotFoundError: pass
cmd=['qemu-system-i386','-machine','pc','-m','16M','-drive','file=test.img,format=raw,if=floppy','-boot','a','-display','none','-no-reboot','-qmp',f'unix:{sock},server=on,wait=off','-debugcon','file:debug.log']
p=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=open('qemu.stderr','w'))
try:
    deadline=time.monotonic()+10
    while not os.path.exists(sock):
        if time.monotonic()>deadline: raise TimeoutError('QMP startup')
        time.sleep(.05)
    s=socket.socket(socket.AF_UNIX); s.connect(sock); f=s.makefile('rwb',buffering=0)
    f.readline()
    def qmp(command,arguments=None):
        req={'execute':command}
        if arguments is not None: req['arguments']=arguments
        f.write((json.dumps(req)+'\n').encode())
        while True:
            r=json.loads(f.readline())
            if 'return' in r: return r['return']
            if 'error' in r: raise RuntimeError(r)
    qmp('qmp_capabilities'); time.sleep(5)
    qmp('human-monitor-command',{'command-line':'sendkey spc'}); time.sleep(10)
    qmp('screendump',{'filename':str(Path('before.ppm').resolve())})
    for key in ['t','e','s','t','dot','p','l','e','ret']:
        qmp('human-monitor-command',{'command-line':'sendkey '+key}); time.sleep(.15)
    time.sleep(8)
    for key in ['c','h','i','l','d','dot','p','l','e','ret']:
        qmp('human-monitor-command',{'command-line':'sendkey '+key}); time.sleep(.15)
    time.sleep(5)
    qmp('screendump',{'filename':str(Path('after.ppm').resolve())})
    qmp('quit')
finally:
    try: p.wait(timeout=3)
    except subprocess.TimeoutExpired: p.kill(); p.wait()

result = Path('debug.log').read_bytes()
expected = None
print('debug markers:', result.decode('ascii', errors='replace'))
import re
m = re.fullmatch(rb'p([0-9A-F]{4})c([0-9A-F]{4})P!@c([0-9A-F]{4})P!', result)
if not m or m.group(1) == m.group(2) or m.group(2) == m.group(3):
    raise SystemExit(f'FAIL: expected {expected!r}, got {result!r}')
print('PASS: distinct parent and LLVM child segments:', m.group(1), m.group(2), m.group(3))
