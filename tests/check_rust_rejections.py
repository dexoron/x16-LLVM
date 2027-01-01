#!/usr/bin/env python3
"""Keep unsupported atomic/foreign ABI/FP code out of the selected Rust profile."""
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'test-results/rust-rejections'
base.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,RUSTC_BOOTSTRAP='1')
cfg=subprocess.run(['rustc','-Zunstable-options','--target',str(ROOT/'targets/rust/x16-pros-experimental.json'),'--print','cfg'],env=env,capture_output=True,text=True,check=True).stdout
assert 'target_has_atomic=' not in cfg,cfg
cases={
 'atomic':'use core::sync::atomic::AtomicU32; static X:AtomicU32=AtomicU32::new(0);',
 'foreign':'extern "C" {fn pros_exit(x:i32)->!;} #[no_mangle] pub extern "C" fn bad()->! {unsafe{pros_exit(0)}}',
 'float':'#[no_mangle] pub extern "C" fn rust_float(x:f32)->f32 {x+1.0}',
}
for name,body in cases.items():
 crate=base/name
 (crate/'src').mkdir(parents=True,exist_ok=True)
 (crate/'Cargo.toml').write_text(f'''[package]
name="pros_negative_{name}"
version="0.1.0"
edition="2021"
[lib]
crate-type=["staticlib"]
[profile.release]
panic="abort"
''')
 (crate/'src/lib.rs').write_text('''#![no_std]
extern "C" {fn pros_rust_exit(x:i32)->!;}
#[panic_handler] fn panic(_: &core::panic::PanicInfo)->!{unsafe{pros_rust_exit(70)}}
'''+body)
 archive=crate/'test.a'
 result=subprocess.run([sys.executable,str(ROOT/'scripts/build-rust.py'),str(crate/'Cargo.toml'),'--output',str(archive)],capture_output=True,text=True)
 if name!='float':
  assert result.returncode!=0,(name,result.stdout,result.stderr)
  assert ('AtomicU32' if name=='atomic' else 'Unadapted external Rust symbols') in result.stderr+result.stdout
 else:
  assert result.returncode==0,result.stderr
  source=crate/'main.c'
  source.write_text('extern void rust_float(void); int pros_main(const char *args){(void)args;rust_float();return 0;}')
  ple=crate/'bad.ple';ple.unlink(missing_ok=True)
  result=subprocess.run([str(ROOT/'tools/pros-clang'),'--pros-experimental-rust',str(source),str(archive),'-o',str(ple)],capture_output=True,text=True)
  assert result.returncode!=0 and 'unsupported instruction' in result.stderr,result.stderr
  assert not ple.exists()
 (crate/'result.txt').write_text(result.stdout+result.stderr)
print('PASS: atomics absent, foreign direct C calls rejected, selected floating code rejected')
