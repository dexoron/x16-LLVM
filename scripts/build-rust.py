#!/usr/bin/env python3
"""Opt-in Rust 1.100.1 integer no_std/core archive builder (unstable bootstrap)."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from pros_sdk.common import VERSIONS, record, run
from pros_sdk.elf import ELF
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('manifest',type=Path)
p.add_argument('--opt',choices=['2','s','z'],default='2')
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
version=run(['rustc','-Vv'],capture_output=True,text=True).stdout
if 'release: 1.100.1\n' not in version or 'LLVM version: 23.1.5\n' not in version:
    raise SystemExit('Requires rustc 1.100.1 with LLVM 23.1.5 and rust-src')
manifest=a.manifest.resolve()
target=ROOT/'targets/rust/x16-pros-experimental.json'
out=ROOT/'build/rust'/a.opt
out.mkdir(parents=True,exist_ok=True)
env=dict(os.environ)
for key in list(env):
    if key.startswith(('CARGO_ENCODED_RUSTFLAGS','RUSTFLAGS','RUSTC_WRAPPER','RUSTC_WORKSPACE_WRAPPER')): env.pop(key)
env.update(RUSTC_WRAPPER='', RUSTC_WORKSPACE_WRAPPER='', RUSTC_BOOTSTRAP='1',CARGO_TARGET_DIR=str(out),
           RUSTFLAGS=f'-Copt-level={a.opt} -Cembed-bitcode=no -Cforce-unwind-tables=no -Cforce-frame-pointers=yes -Cllvm-args=-disable-tail-calls')
cmd=['cargo','build','--offline','--release','-Zjson-target-spec','-Zbuild-std=core,compiler_builtins',
     '--target',str(target),'--manifest-path',str(manifest),'--message-format=json-render-diagnostics']
result=subprocess.run(cmd,env=env,cwd=ROOT,capture_output=True,text=True)
sys.stderr.write(result.stderr)
if result.returncode: raise SystemExit(result.returncode)
archives=[]
for line in result.stdout.splitlines():
    try: message=json.loads(line)
    except ValueError: continue
    if message.get('reason')=='compiler-artifact' and 'staticlib' in message.get('target',{}).get('crate_types',[]):
        archives.extend(Path(f) for f in message['filenames'] if f.endswith('.a'))
if len(archives)!=1: raise SystemExit('Expected exactly one staticlib artifact')
archive=archives[0]
# Archive members must contain real ELF32-i386 code, not host objects or bitcode.
names=run(['llvm-ar','t',archive],capture_output=True,text=True).stdout.splitlines()
if not names or len(set(names))!=len(names): raise SystemExit('Empty/duplicate archive members')
defined=set()
undefined=set()
for name in names:
    data=run(['llvm-ar','p',archive,name],capture_output=True).stdout
    elf=ELF(data,expected_type=1)
    for table in elf.symbols.values():
        for sym in table:
            if sym['name'] and sym['info'] >> 4 in (1,2):
                (defined if sym['section'] else undefined).add(sym['name'])
external=undefined-defined
print('Rust archive external symbols:',sorted(external))
redirect={name:'pros_rust_'+name for name in ('memcpy','memmove','memset','memcmp')}
allowed={'pros_rust_exit','pros_rust_write_text','pros_rust_call_i32', *redirect}
if external-allowed: raise SystemExit('Unadapted external Rust symbols: '+str(sorted(external-allowed)))
a.output.parent.mkdir(parents=True,exist_ok=True)
# Rebind standard memory references to reviewed stack-alignment bridges.
import tempfile
with tempfile.TemporaryDirectory(dir=out) as directory:
    members=[]
    for index,name in enumerate(names):
        member=Path(directory)/f'member{index}.o'
        member.write_bytes(run(['llvm-ar','p',archive,name],capture_output=True).stdout)
        rewrites=['--redefine-sym='+name+'='+redirect[name] for name in sorted(external & redirect.keys())]
        if rewrites: run(['llvm-objcopy',*rewrites,member])
        members.append(member)
    a.output.unlink(missing_ok=True)
    run(['llvm-ar','rcsD',a.output.resolve(),*members])
metadata={'schema':0,'object':record(a.output),'target':VERSIONS['target'],'language':'rust',
          'rustc_version':version,'target_spec':record(target),'command':cmd,'rustflags':env['RUSTFLAGS'],
          'manifest':record(manifest),'sources':[record(f) for f in sorted((manifest.parent/'src').rglob('*.rs'))],
          'members':names,'memory_bridges':{k:v for k,v in redirect.items() if k in external},'restriction':'integer no_std/core; final linked ISA must pass SDK scan'}
Path(str(a.output)+'.pros.json').write_text(json.dumps(metadata,indent=2)+'\n')
print(a.output)
