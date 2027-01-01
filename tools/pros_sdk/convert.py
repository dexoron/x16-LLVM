"""Checked conversion for the SDK's closed, non-LTO producer contract."""
import hashlib
import json
from pathlib import Path
import struct
from .common import ROOT, VERSIONS, digest
from .elf import ELF
from .ple import validate_ple

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def verify_manifest(data, manifest):
    require(manifest.get('schema') == 0 and manifest.get('profile') == 'experimental-original',
            'missing/unsupported SDK link manifest')
    require(manifest.get('elf_sha256') == hashlib.sha256(data).hexdigest(), 'ELF hash mismatch')
    require(manifest.get('script_sha256') == digest(ROOT / 'ld/pros-single.ld'), 'link script mismatch')
    require(manifest.get('inputs'), 'missing producer inputs')
    require(manifest.get('target') == VERSIONS['target'], 'manifest target mismatch')
    for item in manifest['inputs']:
        require(digest(item['path']) == item['sha256'], 'producer input hash mismatch')
    require(manifest.get('relocations') == 'lld --emit-relocs; same-segment v0', 'missing relocation contract')

def convert(data, manifest):
    verify_manifest(data, manifest)
    elf = ELF(data)
    sections = elf.sections
    allocated = []
    payload = bytearray(0xe000)
    for s in sections:
        if not s['flags'] & 2:
            require(s['type'] in (0, 1, 2, 3, 9), 'unsupported nonallocated section type')
            continue
        require(s['name'] in ('.text', '.rodata', '.data', '.bss', '.init_array'), 'unsupported allocated section '+s['name'])
        expected = {'.text': (1, 6), '.rodata': (1, 2), '.data': (1, 3), '.bss': (8, 3), '.init_array': (14 if s['size'] else 1, 3 if s['size'] else 2)}[s['name']]
        flags = s['flags']
        if s['name'] == '.rodata' and flags in (0x12, 0x32):
            flags = 2  # LLD's immutable SHF_MERGE / SHF_STRINGS output.
        require((s['type'], flags) == expected, f'invalid allocated section flags/type {s["name"]} {s["type"]} {s["flags"]}')
        a, b = s['addr'], s['addr'] + s['size']
        require(0x10 <= a <= b <= 0xe000, 'image/stack/null collision')
        require(not s['align'] or a % s['align'] == 0, 'section address misalignment')
        if not s['size']:
            continue
        require(not any(a < x['addr'] + x['size'] and x['addr'] < b for x in allocated), 'section overlap')
        allocated.append(s)
        if s['type'] != 8:
            payload[a:b] = elf.section_data(s)
    require(allocated, 'empty image')
    require(sum(s['name'] == '.text' for s in allocated) == 1, 'missing/duplicate text')
    require(len({s['name'] for s in allocated}) == len(allocated), 'duplicate allocated section')
    end = max(s['addr'] + s['size'] for s in allocated)
    text = next(s for s in allocated if s['name'] == '.text')
    require(elf.entry == text['addr'] == 0x10, 'entry must be SDK CRT at 0x10')
    loads = []
    for p in elf.programs:
        require(p['type'] == 1, 'unsupported program header')
        a, b = p['vaddr'], p['vaddr'] + p['memsz']
        require(p['vaddr'] == p['paddr'] and p['filesz'] <= p['memsz'], 'VMA/LMA or segment-size mismatch')
        require(0x10 <= a <= b <= end, 'load range outside image')
        require(p['flags'] in (4, 5, 6), 'invalid load permissions')
        require(p['align'] in (0, 1) or
                (not p['align'] & (p['align'] - 1) and
                 p['offset'] % p['align'] == a % p['align']), 'invalid load alignment')
        elf.read(p['offset'], p['filesz'])
        require(not any(a < x['vaddr'] + x['memsz'] and x['vaddr'] < b for x in loads), 'overlapping loads')
        loads.append(p)
    for s in allocated:
        matches = [p for p in loads if p['vaddr'] <= s['addr'] and
                   s['addr'] + s['size'] <= p['vaddr'] + p['memsz']]
        require(len(matches) == 1, 'section not covered by exactly one load')
        p = matches[0]
        require(p['flags'] == (5 if s['name'] == '.text' else 6 if s['flags'] & 1 else 4), 'section/load permissions mismatch')
        if s['type'] != 8:
            require(s['offset'] == p['offset'] + s['addr'] - p['vaddr'] and
                    s['offset'] + s['size'] <= p['offset'] + p['filesz'], 'section/load file mapping mismatch')
    for p in loads:
        # Every load byte must correspond to an admitted section or zero alignment padding.
        for i, byte in enumerate(elf.read(p['offset'], p['filesz'])):
            addr = p['vaddr'] + i
            if not any(s['type'] != 8 and s['addr'] <= addr < s['addr'] + s['size'] for s in allocated):
                require(byte == 0, 'nonzero unclaimed load data')
    require(elf.symbols, 'stripped input is unsupported')
    symbols = [sym for table in elf.symbols.values() for sym in table]
    for sym in symbols[1:]:
        require(sym['section'] != 0 or not sym['name'], 'undefined symbol')
        require(sym['section'] != 0xfff1 or (sym['info'] & 15 == 4 or (sym['name'] == '__heap_end' and sym['value'] == 0xdff0)), 'absolute address symbols are unsupported')
        if sym['section'] and sym['section'] < 0xff00:
            s = elf.index(sym['section'])
            if s['flags'] & 2:
                require(s['addr'] <= sym['value'] <= sym['value'] + sym['size'] <= s['addr'] + s['size'], 'symbol outside its section')
    for name in ('_start', '__bss_start', '__bss_end', '__image_end'):
        require(sum(sym['name'] == name for sym in symbols) == 1, 'missing/duplicate layout symbol ' + name)
    named = {s['name']: s['value'] for s in symbols if s['name']}
    bss = next((s for s in sections if s['name'] == '.bss'), None)
    require(bss and named['__bss_start'] == bss['addr'] and
            named['__bss_end'] == bss['addr'] + bss['size'] and
            named['__image_end'] == end and named['_start'] == elf.entry, 'layout symbols disagree')
    require(named.get('__heap_begin') == end and named.get('__heap_end') == 0xdff0 and end <= 0xdff0, 'heap layout disagrees')
    init = next(s for s in sections if s['name'] == '.init_array')
    require(init['size'] % 4 == 0 and init['addr'] % 4 == 0 and named.get('__init_array_start') == init['addr'] and named.get('__init_array_end') == init['addr']+init['size'], 'invalid initializer array')
    seen = set()
    count = 0
    for r in sections:
        if r['type'] != 9:
            continue
        target = elf.index(r['info'])
        require(target['flags'] & 2, 'relocation target must be allocated')
        require(r['entsize'] == 8 and r['size'] % 8 == 0 and r['link'] in elf.symbols, 'invalid relocation table')
        table = elf.symbols[r['link']]
        for off in range(r['offset'], r['offset'] + r['size'], 8):
            place, info = elf.unpack('<II', off)
            idx, kind = info >> 8, info & 255
            width = {1: 4, 2: 4, 20: 2}.get(kind)
            require(width is not None and idx < len(table), 'unsupported relocation/symbol')
            require(target['addr'] <= place and place + width <= target['addr'] + target['size'], 'relocation outside target')
            require(not any(place + i in seen for i in range(width)), 'overlapping relocations')
            seen.update(range(place, place + width))
            sym = table[idx]
            if sym['section'] == 0xfff1:
                require(sym['name'] == '__heap_end' and kind in (1,20) and int.from_bytes(payload[place:place+width], 'little') == 0xdff0, 'unsupported absolute heap boundary')
                count += 1
                continue
            require(0 < sym['section'] < len(sections), 'relocation needs same-segment symbol')
            s = sections[sym['section']]
            require(s['flags'] & 2, 'relocation to nonallocated symbol')
            value = int.from_bytes(payload[place:place + width], 'little')
            if kind == 2:
                require(target['name'] == '.text' and place >= 2 and
                        payload[place-2:place] in (b'\x66\xe8', b'\x66\xe9'), 'PC32 requires near call/jump')
                require(s['name'] == '.text' and s['addr'] <= sym['value'] < s['addr'] + s['size'], 'PC32 target outside code')
                require(value == (sym['value'] - place - 4) & 0xffffffff, 'unsupported PC32 addend')
            else:
                # Section-symbol addends may select any byte or one-past that section.
                # Named symbol addends stay inside its declared extent, or must be zero.
                limit = s['addr'] + s['size'] if sym['info'] & 15 == 3 else sym['value'] + sym['size']
                require(0x10 <= sym['value'] <= value <= limit <= end, f'absolute offset/addend outside symbol extent: {sym["name"]} S={sym["value"]:x} V={value:x} limit={limit:x}')
            count += 1
    for place in range(init['addr'], init['addr']+init['size'], 4):
        require(all(place+i in seen for i in range(4)), 'initializer lacks retained pointer relocation')
        fn = int.from_bytes(payload[place:place+4], 'little')
        require(text['addr'] <= fn < text['addr']+text['size'], 'initializer outside code')
    require(count, 'missing retained relocations')
    header = bytearray(0x1050)
    struct.pack_into('<3sB6H', header, 0, b'PLE', 1, 1, 0, elf.entry, 0, 0xfffe, 1)
    header[16:25] = b'x16-LLVM\0'
    header[48:52] = b'SDK\0'
    struct.pack_into('<HIH', header, 0x1040, 0, 0x1050, end)
    ple = bytes(header + payload[:end])
    validate_ple(ple)
    # Original loader rounds whole file, then adds (SP >> 4) + 1.
    arena = (len(ple) + 15) // 16 + 0x1000
    require(arena <= 0x7000 and 0x1050 // 16 + 0x1000 <= arena, 'loader arena overflow')
    report = {'schema': 0, 'profile': manifest['profile'], 'entry': elf.entry,
              'image_end': end, 'heap_begin': end, 'heap_end': 0xdff0, 'heap_capacity': 0xdff0-end, 'stack_bottom': 0xe000, 'stack_reservation': 8192,
              'loader_arena_paragraphs': arena, 'relocations': count,
              'sections': {s['name']: s['size'] for s in allocated},
              'ple_sha256': hashlib.sha256(ple).hexdigest()}
    return ple, report

def main():
    import argparse
    import os
    import tempfile
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--elf', required=True)
    p.add_argument('--manifest', required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--report', required=True)
    args = p.parse_args()
    try:
        ple, report = convert(Path(args.elf).read_bytes(), json.loads(Path(args.manifest).read_text()))
        output = Path(args.output)
        with tempfile.NamedTemporaryFile(dir=output.resolve().parent, delete=False) as f:
            temporary = Path(f.name)
            f.write(ple)
        try:
            Path(args.report).write_text(json.dumps(report, indent=2) + '\n')
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)
    except (ValueError, KeyError, OSError, UnicodeError, TypeError) as e:
        p.exit(1, f'pros-elf2ple: rejected: {e}\n')
