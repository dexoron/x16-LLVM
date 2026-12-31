#!/usr/bin/env python3
"""Run the original OS on a disposable disk; readiness and native return markers.

No fixed boot sleep: AUTOEXEC is a native result supervisor. A deadline without
completion fails, even when a pre-return C marker was observed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from pros_sdk.common import VERSIONS, record, run

def prepare(program, out, osroot):
    revision = run(['git', '-C', osroot, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if revision != VERSIONS['os_commit']:
        raise ValueError('OS baseline drift')
    if run(['git', '-C', osroot, 'diff', '--name-only', 'HEAD'], capture_output=True, text=True).stdout:
        raise ValueError('OS has tracked modifications')
    base = osroot / 'disk_img/x16pros.img'
    disk = out / 'os.img'
    shutil.copyfile(base, disk)
    # Existing OS build-time option, no source modification. This avoids keyboard
    # interaction at the boot logo in both emulators.
    kernel = out / 'KERNEL.BIN'
    run(['nasm', '-f', 'bin', '-d', 'NO_LOGO_DISPLAY', 'src/kernel/kernel.asm', '-o', kernel], cwd=osroot)
    if kernel.stat().st_size > 62464: raise ValueError('kernel exceeds original load budget')
    native = out / 'AUTOEXEC.BIN'
    run(['nasm', '-f', 'bin', ROOT / 'tests/harness/autoexec.asm', '-o', native])
    off = out / 'xms.cfg'
    off.write_text('OFF')
    first = out / 'first.cfg'
    first.write_text('0')
    for source, target in ((kernel, 'KERNEL.BIN'), (native, 'AUTOEXEC.BIN'), (program, 'TEST.PLE'), (off, 'CONF.DIR/XMS.CFG'), (first, 'CONF.DIR/FIRST_B.CFG')):
        run(['mcopy', '-o', '-i', disk, source, '::/' + target])
    return disk, {'os_revision': revision, 'base_image': record(base), 'prepared_image': record(disk), 'kernel': record(kernel),
                  'native_supervisor': record(native), 'program': record(program),
                  'configuration': {'xms': False, 'logo': False, 'first_boot': False}}

def observe(log, process, timeout):
    deadline = time.monotonic() + timeout
    ready = False
    data = b''
    while time.monotonic() < deadline:
        data = log.read_bytes() if log.exists() else b''
        ready |= b'@R@' in data
        if b'@D@' in data or b'@F@' in data:
            break
        if process.poll() is not None:
            break
        time.sleep(0.05)
    return data, ready

def execute(program, out, emulator, timeout, osroot, bochs=None):
    out.mkdir(parents=True, exist_ok=True)
    disk, evidence = prepare(program, out, osroot)
    if emulator == 'qemu':
        exe = shutil.which('qemu-system-i386')
        firmware = Path('/usr/share/qemu/bios-256k.bin')
        cmd = [exe, '-machine', 'pc', '-cpu', '486,-fpu', '-m', '16M', '-bios', str(firmware),
               '-drive', f'file={disk},format=raw,if=floppy', '-boot', 'a',
               '-display', 'none', '-no-reboot', '-no-shutdown', '-debugcon', f'file:{out / "debug.log"}']
        log = out / 'debug.log'
        cpu = '486,-fpu'
    else:
        if not bochs: raise ValueError('--bochs executable is required')
        build_config = bochs.parent / 'config.h'
        if not build_config.exists() or not re.search(r'^#define BX_CPU_LEVEL 3\s*$', build_config.read_text(), re.M):
            raise ValueError('Bochs qualification requires an independently verifiable CPU-level-3 build config.h')
        exe = str(bochs)
        firmware = ROOT / 'research/bochs/source/bochs/bios/BIOS-bochs-legacy'
        config = out / 'bochsrc'
        config.write_text(f'''megs: 16
romimage: file={firmware}
vgaromimage: file=/usr/share/qemu/vgabios-stdvga.bin
floppya: 1_44={disk}, status=inserted
boot: floppy
display_library: nogui
port_e9_hack: enabled=1
log: {out / 'bochs.log'}
panic: action=report
error: action=report
info: action=report
debug: action=ignore
pci: enabled=0
''')
        cmd = [exe, '-q', '-f', str(config)]
        log = out / 'stdout.log'
        cpu = 'i386 (configured build)'
    for name in ('debug.log', 'stdout.log', 'stderr.log'):
        (out / name).unlink(missing_ok=True)
    started = time.monotonic()
    with (out / 'stdout.log').open('wb') as stdout, (out / 'stderr.log').open('wb') as stderr:
        process = subprocess.Popen(cmd, cwd=out, stdout=stdout, stderr=stderr)
        try:
            data, ready = observe(log, process, timeout)
        finally:
            process.terminate()
            try: process.wait(timeout=3)
            except subprocess.TimeoutExpired: process.kill(); process.wait()
    statuses = re.findall(rb'~([0-9A-F]{8})~', data)
    bases = re.findall(rb'\^([0-9A-F]{4})\^', data)
    result = {**evidence, 'emulator': record(exe), 'firmware': record(firmware),
              'vga_firmware': record('/usr/share/qemu/vgabios-stdvga.bin'), 'cpu': cpu,
              'command': cmd, 'elapsed_seconds': round(time.monotonic() - started, 3),
              'ready': ready, 'native_returns': data.count(b'@A@') + data.count(b'@D@'),
              'statuses': [int(s, 16) for s in statuses],
              'load_bases': [int(b, 16) for b in bases], 'debug': data.decode('ascii', errors='replace')}
    if not ready: reason = 'boot-not-ready'
    elif b'@F@' in data: reason = 'native-supervisor-failed'
    elif len(statuses) != 2: reason = 'missing-result-or-timeout'
    elif any(int(s, 16) for s in statuses): reason = 'incorrect-result'
    elif b'@D@' not in data: reason = 'native-return-failed'
    elif len(set(bases)) != 2: reason = 'load-base-test-failed'
    else: reason = 'pass'
    result['result'] = reason
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('result','elapsed_seconds','statuses','load_bases','native_returns')}))
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('program', type=Path)
    p.add_argument('--emulator', choices=['qemu','bochs'], default='qemu')
    p.add_argument('--bochs', type=Path)
    p.add_argument('--timeout', type=float, default=45)
    p.add_argument('--output', type=Path, default=ROOT / 'test-results/guest')
    p.add_argument('--os', type=Path, default=ROOT.parent / 'x16-PRos')
    a = p.parse_args()
    try:
        r = execute(a.program.resolve(), a.output.resolve(), a.emulator, a.timeout,
                    a.os.resolve(), a.bochs.resolve() if a.bochs else None)
        sys.exit(0 if r['result'] == 'pass' else 1)
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        p.exit(1, str(e) + '\n')
