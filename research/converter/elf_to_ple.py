#!/usr/bin/env python3
"""Strict research prototype for a constrained linked ELF, NOT a general converter."""
import struct, sys
from pathlib import Path

def fail(msg): raise ValueError(msg)
def read_at(data, off, size):
    if off < 0 or size < 0 or off + size > len(data): fail('file range outside input')
    return data[off:off+size]
def name_at(data, off):
    if off >= len(data): fail('string offset outside table')
    end=data.find(b'\0',off)
    if end < 0: fail('unterminated string')
    return data[off:end].decode('ascii')
def convert(data):
    if len(data)<52 or data[:7]!=b'\x7fELF\x01\x01\x01': fail('requires ELF32 little endian')
    h=struct.unpack_from('<16sHHIIIIIHHHHHH', data)
    _,typ,machine,version,entry,phoff,shoff,flags,ehsz,phentsz,phnum,shentsz,shnum,shstrndx=h
    if typ!=2 or machine!=3 or version!=1 or flags or ehsz!=52: fail('requires i386 ET_EXEC')
    if phentsz!=32 or not phnum: fail('invalid program table')
    pht=read_at(data,phoff,phentsz*phnum)
    for i in range(phnum):
        pt,po,pv,pp,pf,pm,pflags,pa=struct.unpack_from('<IIIIIIII',pht,i*32)
        if pt not in (1,0x6474e551): fail('unsupported program header')
        if pt==1:
            if pv!=pp or pf>pm or pv+pm>0xE000: fail('invalid load segment')
            if pflags & 2 and pflags & 1: fail('writable executable load segment')
            read_at(data,po,pf)
    if shentsz!=40 or not shnum or shstrndx>=shnum: fail('invalid section table')
    raw=read_at(data,shoff,shentsz*shnum)
    sections=[struct.unpack_from('<IIIIIIIIII',raw,i*40) for i in range(shnum)]
    shstr=sections[shstrndx]; strings=read_at(data,shstr[4],shstr[5])
    names=[name_at(strings,s[0]) for s in sections]
    allowed={'.text','.rodata','.data','.bss'}
    alloc=[]; payload=bytearray(0xE000)
    for i,s in enumerate(sections):
        _,kind,attr,addr,offset,size,link,info,alignment,entsize=s
        if not (attr & 2) or not size: continue
        if names[i] not in allowed or kind not in (1,8) or attr & 0x400: fail('unsupported allocated section '+names[i])
        if attr & 1 and attr & 4: fail('writable executable section')
        if addr<0x10 or addr+size>0xE000: fail('allocated section out of range')
        if alignment and (alignment & (alignment-1) or addr % alignment): fail('bad alignment')
        if any(addr<end and begin<addr+size for begin,end in alloc): fail('overlapping sections')
        alloc.append((addr,addr+size))
        if kind==1: payload[addr:addr+size]=read_at(data,offset,size)
    if not any((s[2]&4) and s[3]<=entry<s[3]+s[5] for s in sections): fail('entry outside executable section')
    if not alloc: fail('no allocated sections')
    end=max(b for a,b in alloc); count=0
    for s in sections:
        _,kind,attr,addr,offset,size,link,info,alignment,entsize=s
        if kind not in (4,9): continue
        if info>=shnum: fail('invalid relocation target')
        if not (sections[info][2]&2): continue
        if kind!=9 or entsize!=8 or size%8 or link>=shnum: fail('unsupported relocation table')
        sym=sections[link]
        if sym[1]!=2 or sym[9]!=16 or sym[6]>=shnum: fail('missing symbol table')
        symdata=read_at(data,sym[4],sym[5]); strsec=sections[sym[6]]; symstr=read_at(data,strsec[4],strsec[5]); target=sections[info]
        for off in range(offset,offset+size,8):
            place,ri=struct.unpack('<II',read_at(data,off,8)); index=ri>>8; rtype=ri&255
            width={1:4,2:4,20:2}.get(rtype)
            if width is None or not(target[3]<=place and place+width<=target[3]+target[5]): fail('unsupported/out-of-range relocation')
            if (index+1)*16>len(symdata): fail('invalid relocation symbol')
            stname,sv,sz,stinfo,other,shndx=struct.unpack_from('<IIIBBH',symdata,index*16)
            nm=name_at(symstr,stname)
            if shndx==0xfff1:
                if nm!='__bss_size' or rtype!=20: fail('unsupported absolute symbol '+nm)
                bss=[x for j,x in enumerate(sections) if names[j]=='.bss']
                if len(bss)!=1 or sv!=bss[0][5] or int.from_bytes(payload[place:place+width],'little')!=sv: fail('inconsistent BSS size')
            elif shndx==0 or shndx>=shnum or not(sections[shndx][2]&2): fail('undefined or nonallocated symbol')
            if rtype==2:
                if place<2 or payload[place-2:place] not in (b'\x66\xe8',b'\x66\xe9'): fail('unsupported PC-relative instruction')
                delta=int.from_bytes(payload[place:place+4],'little',signed=True)
                dest=place+4+delta
                if not any((t[2]&4) and t[3]<=dest<t[3]+t[5] for t in sections): fail('PC-relative target outside code')
            if rtype in (1,20) and shndx!=0xfff1:
                val=int.from_bytes(payload[place:place+width],'little')
                if not 0x10<=val<=end: fail('absolute offset outside image')
            count+=1
    if not count: fail('no retained relocations; require linked --emit-relocs input')
    hdr=bytearray(0x1050)
    struct.pack_into('<3sB6H',hdr,0,b'PLE',1,1,0,entry,0,0xfffe,1)
    hdr[16:25]=b'ELF TEST\0'; hdr[48:52]=b'LAB\0'
    struct.pack_into('<HIH',hdr,0x1040,0,0x1050,end)
    return hdr+payload[:end]
if __name__=='__main__':
    try: Path(sys.argv[2]).write_bytes(convert(Path(sys.argv[1]).read_bytes()))
    except (ValueError,UnicodeDecodeError,IndexError,struct.error) as e: print('rejected:',e,file=sys.stderr); sys.exit(1)
