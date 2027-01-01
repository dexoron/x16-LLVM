"""Closed experimental producer profile; no host library search paths."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
VERSIONS = json.loads((ROOT / 'toolchain/versions.json').read_text())
FLAGS = ['--no-default-config', '-target', 'i386-unknown-none-elf', '-m16', '-march=i386', '-mstack-alignment=16',
         '-ffreestanding', '-fno-optimize-sibling-calls', '-fno-builtin', '-fno-pic', '-fno-pie',
         '-fno-stack-protector', '-fno-unwind-tables',
         '-fno-asynchronous-unwind-tables', '-mno-sse', '-mno-mmx',
         '-mno-80387', '-msoft-float', '-nostdinc',
         '-isystem', str(ROOT / 'include'), '-std=c11']

def run(args, **kw):
    # Clang honors these variables even when the SDK controls command flags.
    env = {k: v for k, v in os.environ.items() if k not in
           ('CPATH', 'C_INCLUDE_PATH', 'CPLUS_INCLUDE_PATH', 'LIBRARY_PATH',
            'COMPILER_PATH', 'SDKROOT', 'CCC_OVERRIDE_OPTIONS', 'CLANG_CONFIG_FILE')}
    return subprocess.run([str(x) for x in args], check=True, env=env, **kw)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def record(path):
    p = Path(path).resolve()
    return {'path': str(p), 'sha256': digest(p)}

def check_tools():
    versions = {}
    for tool in ('clang', 'ld.lld', 'llvm-ar', 'nasm', 'objdump'):
        path = shutil.which(tool)
        if not path:
            raise ValueError(f'missing tool: {tool}')
        line = run([path, '--version'], capture_output=True, text=True).stdout.strip()
        if tool in ('clang', 'ld.lld', 'llvm-ar') and not re.search(r'\b23\.1\.5\b', line):
            raise ValueError(f'{tool}: requires 23.1.5, found {line}')
        versions[tool] = {**record(path), 'version': line}
    return versions

def check_isa(path):
    """Decode code16 executable sections and admit only enumerated 386 mnemonics.

    This is an instruction audit, not a proof of control flow or memory safety.
    GNU objdump's i8086 mode is necessary; LLVM's default ELF mode decodes 32-bit.
    """
    listing = run(['objdump', '-d', '-w', '-Mintel,i8086', path],
                  capture_output=True, text=True).stdout
    allowed = set('''mov movzx movsx lea push pushd pop popd pusha popa pushad popad pushf popf
        pushfd popfd call callw calld ret retw retd retf lret leave enter nop xchg
        add adc sub sbb inc dec neg not and or xor test cmp mul imul div idiv
        shl shr sal sar shld shrd rol ror rcl rcr bsf bsr bt bts btr btc
        cdq cwd cwde cbw clc stc cmc cld std cli sti int int3 iret out in hlt
        movs movsb movsw movsd stos stosb stosw stosd lods lodsb lodsw lodsd
        scas scasb scasw scasd cmps cmpsb cmpsw cmpsd loop loope loopne
        jmp jcxz jecxz'''.split())
    conditions = 'a ae b be c e g ge l le na nae nb nbe nc ne ng nge nl nle no np ns nz o p pe po s z'.split()
    allowed.update('j' + c for c in conditions)
    allowed.update('set' + c for c in conditions)
    count = 0
    for line in listing.splitlines():
        m = re.match(r'^\s*[0-9a-f]+:\s+(?:[0-9a-f]{2} )+\s+(.+)$', line)
        if not m:
            continue
        words = m[1].split()
        while words and words[0] in ('addr32', 'data32', 'rep', 'repz', 'repnz', 'cs', 'ds', 'ss', 'es'):
            words.pop(0)
        # Clang encodes ctz(nonzero) as F3 BSF: 386 executes BSF; BMI CPUs execute TZCNT.
        # Admit only this exact backwards-compatible encoding, never LZCNT/BSR.
        compat_bsf = words and words[0] == 'tzcnt' and bool(re.search(r'\bf3 (?:66 )?0f bc\b', line))
        if not words or (words[0] not in allowed and not compat_bsf):
            raise ValueError('unsupported instruction: ' + line.strip())
        count += 1
    if not count:
        raise ValueError('no decoded instructions')
    return listing
