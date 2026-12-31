#!/usr/bin/env python3
import struct
from pathlib import Path
from elf_to_ple import convert
original=Path('test.elf').read_bytes()

def expect_bad(name, data):
    try: convert(data)
    except (ValueError, UnicodeDecodeError, IndexError, struct.error) as e: print('PASS', name, str(e))
    else: raise SystemExit('FAIL accepted '+name)

def changed(offset, fmt, value):
    x=bytearray(original); struct.pack_into(fmt,x,offset,value); return bytes(x)

expect_bad('bad-magic',changed(0,'<B',0))
phoff=struct.unpack_from('<I',original,28)[0]
expect_bad('dynamic-header',changed(phoff,'<I',2))
expect_bad('entry-at-null',changed(24,'<I',0))
expect_bad('truncated',original[:100])
shoff=struct.unpack_from('<I',original,32)[0]; n=struct.unpack_from('<H',original,48)[0]
sections=[struct.unpack_from('<IIIIIIIIII',original,shoff+i*40) for i in range(n)]
alloc=next(i for i,s in enumerate(sections) if s[2]&2 and s[5])
expect_bad('stack-overlap',changed(shoff+alloc*40+12,'<I',0xdff0))
rel=next(s for s in sections if s[1]==9 and s[5])
info_off=rel[4]+4
info=struct.unpack_from('<I',original,info_off)[0]
expect_bad('unsupported-relocation',changed(info_off,'<I',(info & ~255)|255))
pc=None
for i in range(0,rel[5],8):
    p,ri=struct.unpack_from('<II',original,rel[4]+i)
    if ri&255==2: pc=p; break
if pc is None: raise SystemExit('missing test PC32 relocation')
target=sections[rel[7]]
file_place=target[4]+pc-target[3]
expect_bad('pc-outside-code',changed(file_place,'<I',0x7fffffff))
print('PASS normal',len(convert(original)))
