#!/usr/bin/env python3
"""A2/A4 value checks at two bases on the selected emulator."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'tests/harness'))
from pros_sdk.common import VERSIONS, record, run
from run_guest import execute
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--emulator',choices=['qemu','bochs'],default='qemu')
p.add_argument('--bochs',type=Path)
p.add_argument('--opts',nargs='+',default=['0','1','2','3','s','z'])
p.add_argument('--languages',nargs='+',choices=['arena','cxx','rust'],default=['arena','cxx'])
a=p.parse_args()
for opt in a.opts:
 for language in a.languages:
    out=ROOT/'test-results'/f'extended-{language}-O{opt}-{a.emulator}'
    out.mkdir(parents=True,exist_ok=True)
    ple=out/'app.ple'
    cc=ROOT/'tools/pros-clang'
    if language=='arena':
        run([cc,'-O'+opt,'--pros-save-temps',ROOT/'tests/runtime/arena.c','-o',ple])
    elif language=='cxx':
        run([ROOT/'tools/pros-clang++','--pros-experimental-cxx','-O'+opt,'--pros-save-temps',
             ROOT/'examples/cxx-basic/main.cpp',ROOT/'examples/cxx-basic/other.cpp','-o',ple])
    else:
        archive=ROOT/'build'/f'librust-O{opt}.a'
        run([sys.executable,ROOT/'scripts/build-rust.py',ROOT/'examples/rust-no-std/Cargo.toml',
             '--opt',opt,'--output',archive])
        adapter=out/'callback.o'
        run(['nasm','-f','elf32',ROOT/'tests/runtime/rust-callback.asm','-o',adapter])
        Path(str(adapter)+'.pros.json').write_text(json.dumps({'schema':0,'object':record(adapter),'target':VERSIONS['target'],'reviewed_test_adapter':record(ROOT/'tests/runtime/rust-callback.asm')}))
        main=out/'main.c'
        main.write_text((ROOT/'examples/rust-no-std/main.c').read_text().replace('int c_callback(int value) {return value*5;}', 'extern int callback_alignment(int); int c_callback(int value) {return callback_alignment(value);}'))
        run([cc,'--pros-experimental-rust','-O'+opt,'--pros-save-temps',
             main,adapter,archive,'-o',ple])
    result=execute(ple,out/'guest',a.emulator,45,ROOT.parent/'x16-PRos',
                   a.bochs.resolve() if a.bochs else None)
    if result['result']!='pass': raise SystemExit(language+' O'+opt+' failed: '+result['result'])
print('PASS: selected A2/A4 matrix')
