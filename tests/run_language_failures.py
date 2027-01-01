#!/usr/bin/env python3
"""Termination must run global destruction and panic must reach native return."""
import argparse
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'tests/harness'))
from pros_sdk.common import run
from run_guest import execute
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--emulator',choices=['qemu','bochs'],default='qemu')
p.add_argument('--bochs',type=Path)
a=p.parse_args()
cases=[('cxx-exit','cpp', '''#include <pros/startup.h>
int state;
struct First { ~First() {if(state!=2) pros_exit(91);} } first;
struct Second { ~Second() {if(state!=1) pros_exit(92);state=2;} } second;
void deep(){state=1;pros_exit(0);}
int pros_main(const char *args){(void)args;deep();return 93;}
''',0),('cxx-capacity','cpp', '''#include <pros/startup.h>
volatile int sink; struct X { ~X() {++sink;} };
'''+ ' '.join('X value'+str(i)+';' for i in range(33))+'''

int pros_main(const char *args){(void)args;return 99;}
''',0xfffffff9),('rust-panic','c','''#include <pros/startup.h>
_Noreturn void rust_panic(void);
int pros_main(const char *args){(void)args;rust_panic();}
''',70)]
for name,ext,body,status in cases:
 out=ROOT/'test-results'/f'{name}-{a.emulator}'
 out.mkdir(parents=True,exist_ok=True)
 source=out/f'main.{ext}';source.write_text(body)
 ple=out/'app.ple'
 if ext=='cpp':
  run([ROOT/'tools/pros-clang++','--pros-experimental-cxx','-O0','--pros-save-temps',source,'-o',ple])
 else:
  run([ROOT/'tools/pros-clang','--pros-experimental-rust','--pros-save-temps',source,ROOT/'build/librust-O2.a','-o',ple])
 result=execute(ple,out/'guest',a.emulator,45,ROOT.parent/'x16-PRos',a.bochs.resolve() if a.bochs else None)
 assert result['statuses']==[status,status] and result['native_returns']==2,result
 assert result['result']==('pass' if status==0 else 'incorrect-result'),result
print('PASS: C++ termination/capacity and Rust panic native return')
