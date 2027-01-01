import json
from pathlib import Path
import sys
from .common import ROOT, FLAGS, VERSIONS, check_isa, check_tools, digest, record, run

def build(poison=False):
    versions = check_tools()
    llvm = ROOT / 'third_party/llvm-project'
    commit = run(['git', '-C', llvm, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if commit != VERSIONS['llvm_commit']:
        raise ValueError('compiler-rt source revision mismatch')
    dirty = run(['git', '-C', llvm, 'status', '--porcelain', '--', 'compiler-rt/lib/builtins',
                 'compiler-rt/LICENSE.TXT'], capture_output=True, text=True).stdout
    if dirty:
        raise ValueError('compiler-rt sources have local modifications')
    out = ROOT / 'build/sysroot/lib'
    out.mkdir(parents=True, exist_ok=True)
    objects = []
    for source in ('runtime/crt/crt0.asm', 'runtime/libpros/output.asm', 'runtime/arena/bounds.asm', 'runtime/rust/bridge.asm'):
        target = out / (Path(source).stem + '.o')
        run(['nasm', '-f', 'elf32', *(['-DPROS_TEST_POISON_BSS'] if poison else []), ROOT / source, '-o', target])
        check_isa(target)
        if target.stem != 'crt0':
            objects.append(target)
    for name in ('runtime/minic/memory.c', 'runtime/arena/arena.c', 'runtime/minic/stdlib.c', 'runtime/cxx/terminate.c'):
        target = out / (Path(name).stem + '.o')
        run(['clang', *FLAGS, '-O0' if name.endswith('terminate.c') else '-O2', '-c', ROOT / name, '-o', target])
        check_isa(target)
        objects.append(target)
    builtin_sources = []
    for name in (ROOT / 'runtime/compiler-rt/builtins.list').read_text().split():
        source = llvm / 'compiler-rt/lib/builtins' / (name + '.c')
        target = out / (name + '.o')
        # compiler-rt's freestanding int_lib.h uses only compiler resource headers.
        resource = run(['clang', '-print-resource-dir'], capture_output=True, text=True).stdout.strip()
        run(['clang', *FLAGS, '-isystem', Path(resource) / 'include', '-O2', '-c', source, '-o', target])
        check_isa(target)
        objects.append(target)
        builtin_sources.append(record(source))
    archive = out / 'libpros.a'
    archive.unlink(missing_ok=True)
    run(['llvm-ar', 'rcsD', archive, *objects])
    metadata = {'schema': 0, 'tools': versions, 'flags': FLAGS, 'llvm_commit': commit,
                'poison_bss': poison, 'builtins': builtin_sources,
                'builtin_headers': [record(p) for p in sorted((llvm/'compiler-rt/lib/builtins').glob('*.h'))],
                'compiler_rt_license': record(llvm/'compiler-rt/LICENSE.TXT'),
                'artifacts': [record(out / 'crt0.o'), record(archive)],
                'sources': [record(p) for d in ('runtime','include','ld','tools/pros_sdk')
                            for p in sorted((ROOT / d).rglob('*'))
                            if p.is_file() and '__pycache__' not in p.parts]}
    (ROOT / 'build/sysroot/manifest.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print('Built experimental integer-only SDK:', out.parent)
    return metadata

if __name__ == '__main__':
    try:
        build('--test-poison-bss' in sys.argv[1:])
    except (ValueError, OSError) as e:
        raise SystemExit(str(e))
