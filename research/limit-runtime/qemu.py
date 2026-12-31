#!/usr/bin/env python3
import json, os, socket, subprocess, time
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
try: os.unlink('qmp.sock')
except FileNotFoundError: pass
cmd=['qemu-system-i386','-machine','pc','-cpu','486,-fpu','-m','16M','-drive','file=test.img,format=raw,if=floppy','-boot','a','-display','none','-no-reboot','-qmp','unix:qmp.sock,server=on,wait=off','-debugcon','file:debug.log','-device','isa-debug-exit,iobase=0xf4,iosize=0x04']
p=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=open('qemu.stderr','w'))
try:
    deadline=time.monotonic()+10
    while not os.path.exists('qmp.sock'):
        if p.poll() is not None or time.monotonic()>deadline: raise RuntimeError('QMP startup failed')
        time.sleep(.05)
    s=socket.socket(socket.AF_UNIX);s.settimeout(10);s.connect('qmp.sock'); f=s.makefile('rwb',buffering=0);f.readline()
    def qmp(command,arguments=None):
        r={'execute':command}
        if arguments is not None:r['arguments']=arguments
        f.write((json.dumps(r)+'\n').encode())
        while True:
            out=json.loads(f.readline())
            if 'return' in out:return out['return']
            if 'error' in out:raise RuntimeError(out)
    qmp('qmp_capabilities');time.sleep(5)
    qmp('human-monitor-command',{'command-line':'sendkey spc'});time.sleep(10)
    for key in ['t','e','s','t','dot','p','l','e','ret']:
        try:qmp('human-monitor-command',{'command-line':'sendkey '+key})
        except (BrokenPipeError,ConnectionResetError,ValueError): break
        time.sleep(.15)
    try: rc=p.wait(timeout=10)
    except subprocess.TimeoutExpired: raise RuntimeError('guest did not report fault within deadline')
    out=Path('debug.log').read_bytes()
    print('debug markers:',out,'QEMU exit:',rc)
    if out==b'VG' and rc==5: print('OBSERVED: last byte accepted, next offset faulted')
    elif out==b'VM' and rc==3: print('OBSERVED: last byte accepted and 32-bit offset reached matching segment alias')
    else: raise RuntimeError('unexpected guest result')
finally:
    if p.poll() is None:p.kill();p.wait()
