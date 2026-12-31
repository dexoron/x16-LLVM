#!/usr/bin/env python3
import struct, sys
p = open(sys.argv[1], 'rb').read()
if len(p) > 0xE000: raise SystemExit('image exceeds experimental 56 KiB bound')
header = bytearray(0x1050)
struct.pack_into('<3sB6H',header,0,b'PLE',1,1,0,0,0,0xfffe,1)
header[0x10:0x10+10]=b'LLVM TEST\0'
header[0x30:0x30+6]=b'RES\0\0\0'
struct.pack_into('<HIH',header,0x1040,0,0x1050,len(p))
open(sys.argv[2],'wb').write(header+p)
