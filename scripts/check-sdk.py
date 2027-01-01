#!/usr/bin/env python3
"""Run the initial C SDK gates; optional Bochs is explicitly reported."""
import argparse
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]

def run(*args):
    subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bochs',type=Path)
    p.add_argument('--rust',action='store_true',help='also run pinned Rust/core experiments')
    a=p.parse_args()
    run('scripts/build-sdk.py','--test-poison-bss')
    run('-m','unittest','discover','-s','tests','-p','test_sdk.py','-v')
    run('tests/run_abi.py')
    run('tests/run_guest_failures.py')
    run('tests/run_extended.py')
    if a.rust:
        run('tests/run_extended.py','--languages','rust','--opts','2','s','z')
        run('tests/run_language_failures.py')
        run('tests/check_rust_rejections.py')
    if a.bochs:
        run('tests/run_abi.py','--emulator','bochs','--bochs',a.bochs)
        run('tests/run_guest_failures.py','--emulator','bochs','--bochs',a.bochs)
        run('tests/run_boundary.py','--bochs',a.bochs)
        run('tests/run_extended.py','--emulator','bochs','--bochs',a.bochs)
        if a.rust:
            run('tests/run_extended.py','--languages','rust','--opts','2','s','z','--emulator','bochs','--bochs',a.bochs)
            run('tests/run_language_failures.py','--emulator','bochs','--bochs',a.bochs)
    else:
        print('Bochs NOT RUN: QEMU checks alone do not qualify segment-limit behavior.',flush=True)
    # Leave an ordinary SDK and a runnable Hello after exercising poisoned BSS.
    run('scripts/build-sdk.py')
    subprocess.run([str(ROOT/'tools/pros-clang'),'-O2','--pros-save-temps',
                    'examples/hello-c/main.c','-o','build/hello.ple'],cwd=ROOT,check=True)
    run('tests/harness/run_guest.py','build/hello.ple','--output','test-results/final-hello-qemu')
    if a.bochs:
        run('tests/harness/run_guest.py','build/hello.ple','--emulator','bochs','--bochs',a.bochs,
            '--output','test-results/final-hello-bochs')
