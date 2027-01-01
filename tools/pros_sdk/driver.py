"""Small strict C driver. Unsupported flags fail instead of being discarded."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
from .common import ROOT, FLAGS, VERSIONS, check_tools, check_isa, digest, record, run
from .convert import convert
from .elf import ELF

def check_source(source, flags, compiler_flags=FLAGS):
    tree = json.loads(run(['clang', *compiler_flags, *flags, '-Xclang', '-ast-dump=json',
                           '-fsyntax-only', source], capture_output=True, text=True).stdout)
    pending = [tree]
    while pending:
        node = pending.pop()
        if not isinstance(node, dict): continue
        kind = node.get('kind', '')
        typ = node.get('type', {}).get('qualType', '')
        import re
        if (kind in ('GCCAsmStmt', 'MSAsmStmt', 'FileScopeAsmDecl', 'AtomicExpr') or
            node.get('tls') or node.get('castKind') == 'IntegralToPointer' or
            re.search(r'\b(float|double|__int128|_Atomic|_Complex)\b', typ)):
            raise ValueError(f'unsupported source feature: {kind} {typ}')
        pending.extend(node.get('inner', []))

def validate_object(path):
    archive = path.suffix == '.a'
    if not archive: ELF(path.read_bytes(), expected_type=1)
    meta = json.loads(Path(str(path) + '.pros.json').read_text())
    if meta.get('schema') != 0 or meta.get('object') != record(path) or meta.get('target') != VERSIONS['target']:
        raise ValueError('object lacks matching SDK provenance: ' + str(path))
    if not archive: check_isa(path)
    elif meta.get("language") != "rust": raise ValueError("only SDK-produced experimental Rust archives admitted")
    elif meta.get('target_spec') != record(ROOT/'targets/rust/x16-pros-experimental.json'):
        raise ValueError('Rust target specification changed; rebuild the archive')
    return meta

def expand(args, depth=0):
    if depth > 4:
        raise ValueError('response-file nesting exceeds four levels')
    result = []
    for arg in args:
        result.extend(expand(shlex.split(Path(arg[1:]).read_text()), depth + 1) if arg.startswith('@') else [arg])
    return result

def main(argv=None, cxx=False):
    compiler_flags = ([f for f in FLAGS if not f.startswith('-std=')] + ['-x', 'c++', '-std=c++17', '-fno-exceptions', '-fno-rtti', '-fno-threadsafe-statics', '-nostdinc++']) if cxx else FLAGS
    args = expand(list(sys.argv[1:] if argv is None else argv))
    if args == ['--help'] or not args:
        print('pros-clang [--pros-profile=experimental-original] [-O0..-Oz] [-c|-S|-E] input.c|input.o ... -o output.ple\n'
              'SDK-produced .o and opt-in Rust .a inputs; integer-only, no LTO/PIC/host libraries.\n'
              '--pros-experimental-cxx for pros-clang++; --pros-experimental-rust for Rust archive links.\n'
              '--pros-print-config  --pros-save-temps  @response-file  -Ipath -Dname -MMD -MF file')
        return
    versions = check_tools()
    if args == ['--pros-print-config']:
        print(json.dumps({'target': VERSIONS['target'], 'flags': compiler_flags, 'language': 'c++' if cxx else 'c',
                          'profile': 'experimental-original', 'tools': versions}, indent=2))
        return
    sources, objects, flags = [], [], []
    output, mode, save = None, None, False
    opt_in = False
    rust_opt_in = False
    i = 0
    while i < len(args):
        a = args[i]
        if a in ('-o', '-I', '-D', '-U', '-MF', '-MT', '-MQ'):
            i += 1
            if i == len(args):
                raise ValueError('missing value for ' + a)
            if a == '-o': output = Path(args[i]).resolve()
            else: flags.extend([a, args[i]])
        elif a in ('-c', '-S', '-E'):
            if mode and mode != a: raise ValueError('conflicting compilation modes')
            mode = a
        elif a == '--pros-experimental-rust': rust_opt_in = True
        elif a == '--pros-experimental-cxx': opt_in = True
        elif a == '--pros-save-temps': save = True
        elif a == '--pros-profile=experimental-original': pass
        elif a in ('-O0','-O1','-O2','-O3','-Os','-Oz','-g','-g0','-Wall','-Wextra','-Werror','-pedantic',
                   '-std=c11','-std=c17','-MMD','-MD','-MP'):
            flags.append(a)
        elif a.startswith(('-I', '-D', '-U')) and len(a) > 2:
            flags.append(a)
        elif not a.startswith('-') and Path(a).suffix in (('.c', '.cpp', '.cc', '.cxx') if cxx else ('.c',)): sources.append(Path(a).resolve())
        elif not a.startswith('-') and Path(a).suffix in ('.o', '.a'): objects.append(Path(a).resolve())
        else: raise ValueError('unsupported option/input: ' + a)
        i += 1
    if cxx and not opt_in: raise ValueError('C++ requires --pros-experimental-cxx')
    if cxx and any(f.startswith('-std=') for f in flags): raise ValueError('C++ profile fixes C++17')
    if not sources and not objects: raise ValueError('no inputs')
    if mode and (len(sources) != 1 or objects): raise ValueError('compile modes require one C source')
    if not mode and any(f in flags for f in ('-g', '-MD')):
        raise ValueError('debug sections/host dependency mode not admitted for PLE link')
    if output is None:
        output = (sources[0].with_suffix({ '-c': '.o', '-S': '.s' }.get(mode, '.ple')) if mode != '-E' else None)
        if not mode: output = Path('a.ple').resolve()
    if not mode and output.suffix.lower() != '.ple': raise ValueError('linked output must have .ple extension')
    if mode:
        if mode != '-E':
            check_source(sources[0], flags, compiler_flags)
        run(['clang', *compiler_flags, *flags, mode, sources[0], *(['-o', output] if output else [])])
        if mode == '-c':
            check_isa(output)
            meta = {'schema': 0, 'object': record(output), 'source': record(sources[0]),
                    'target': VERSIONS['target'], 'flags': compiler_flags + flags, 'language': 'c++' if cxx else 'c', 'compiler': versions['clang']}
            Path(str(output) + '.pros.json').write_text(json.dumps(meta, indent=2) + '\n')
        return
    sdk_manifest = ROOT / 'build/sysroot/manifest.json'
    if not sdk_manifest.exists(): raise ValueError('build SDK first: python3 scripts/build-sdk.py')
    sdk = json.loads(sdk_manifest.read_text())
    for item in (sdk['artifacts'] + sdk['sources'] + sdk['builtins'] +
                 sdk['builtin_headers'] + [sdk['compiler_rt_license']]):
        if digest(item['path']) != item['sha256']:
            raise ValueError('SDK changed; rebuild: ' + item['path'])
    with tempfile.TemporaryDirectory(prefix='pros-', dir=output.parent) as tmp:
        tmp = Path(tmp)
        for n, source in enumerate(sources):
            obj = tmp / f'input{n}.o'
            main([*(['--pros-experimental-cxx'] if cxx else []), *flags, '-c', str(source), '-o', str(obj)], cxx=cxx)
            objects.append(obj)
        for obj in objects:
            if obj.suffix == '.a' and not rust_opt_in: raise ValueError('Rust archive requires --pros-experimental-rust')
            validate_object(obj)
        elf = tmp / 'app.elf'
        mapfile = tmp / 'app.map'
        script = ROOT / 'ld/pros-single.ld'
        lib = ROOT / 'build/sysroot/lib'
        link = ['ld.lld', '-m', 'elf_i386', '-static', '--no-undefined', '--emit-relocs',
                '--build-id=none', '--gc-sections', '-T', script, '-Map=' + str(mapfile), lib / 'crt0.o', *objects,
                lib / 'libpros.a', '-o', elf]
        run(link)
        listing = check_isa(elf)
        # Persist only producer inputs needed to revalidate a saved conversion.
        keep = output.parent / (output.stem + '.pros') if save else tmp / 'evidence'
        keep.mkdir(exist_ok=True)
        import shutil
        copied = []
        for n, obj in enumerate(objects):
            dest = keep / (f'input{n}' + obj.suffix)
            shutil.copyfile(obj, dest)
            copied.append(dest)
        manifest = {'schema': 0, 'profile': 'experimental-original', 'elf_sha256': digest(elf),
                    'script_sha256': digest(script), 'inputs': [record(p) for p in copied] + sdk['artifacts'],
                    'target': VERSIONS['target'], 'flags': FLAGS + flags, 'tools': versions,
                    'relocations': 'lld --emit-relocs; same-segment v0'}
        ple, report = convert(elf.read_bytes(), manifest)
        # Existing successful outputs survive a failed compile/link/conversion.
        staging = tmp / 'app.ple'
        staging.write_bytes(ple)
        if save:
            shutil.copyfile(elf, output.with_suffix('.elf'))
            shutil.copyfile(mapfile, output.with_suffix('.map'))
            output.with_suffix('.link.json').write_text(json.dumps(manifest, indent=2) + '\n')
            output.with_suffix('.dis').write_text(listing)
        output.with_suffix('.validation.json').write_text(json.dumps(report, indent=2) + '\n')
        os.replace(staging, output)
        print(f'{output}: {len(ple)} bytes; image={report["image_end"]}, stack reserve=8192')

def cli(cxx=False):
    try:
        main(cxx=cxx)
    except (ValueError, KeyError, OSError, UnicodeError, subprocess.CalledProcessError) as e:
        diagnostic = e.stderr if isinstance(e, subprocess.CalledProcessError) and e.stderr else str(e)
        if isinstance(diagnostic, bytes): diagnostic = diagnostic.decode(errors='replace')
        print('pros-clang: ' + diagnostic.rstrip(), file=sys.stderr)
        raise SystemExit(1)
