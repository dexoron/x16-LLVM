#!/usr/bin/env python3
import json, os, socket, subprocess, time
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sock='qmp.sock'
try: os.unlink(sock)
except FileNotFoundError: pass
cmd=['qemu-system-i386','-machine','pc','-cpu','486,-fpu','-m','16M','-drive','file=test.img,format=raw,if=floppy','-boot','a','-display','none','-no-reboot','-qmp',f'unix:{sock},server=on,wait=off','-debugcon','file:debug.log']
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
    regs=qmp('human-monitor-command',{'command-line':'info registers'})
    Path('registers.txt').write_text(regs)
    print(regs)
    qmp('quit')
finally:
    try: p.wait(timeout=3)
    except subprocess.TimeoutExpired: p.kill(); p.wait()

result = Path('debug.log').read_bytes()
expected = b'VH'
print('debug markers:', result.decode('ascii', errors='replace'))
if result != expected:
    raise SystemExit(f'FAIL: expected {expected!r}, got {result!r}')
print('PASS: expected guest markers observed')
