"""Bounded ELF32 parser. Values are Python integers; slices are checked first."""
import struct

class ELF:
    def __init__(self, data, expected_type=2):
        self.data = bytes(data)
        if len(data) > 16 * 1024 * 1024:
            raise ValueError('ELF exceeds profile parser size limit')
        h = self.unpack('<16sHHIIIIIHHHHHH', 0)
        ident, typ, machine, version, self.entry, po, so, flags, eh, pe, pn, se, sn, ss = h
        if ident[:9] != b'\x7fELF\x01\x01\x01\x00\x00' or any(ident[9:]):
            raise ValueError('requires ELF32 little-endian System V')
        if (typ, machine, version, flags, eh) != (expected_type, 3, 1, 0, 52):
            raise ValueError('requires static i386 ELF with canonical header')
        if se != 40 or not 1 <= sn <= 4096 or not 0 < ss < sn:
            raise ValueError('invalid section table')
        self.read(so, sn * se)
        self.sections = [dict(zip(('nameoff','type','flags','addr','offset','size','link','info','align','entsize'),
                                  self.unpack('<10I', so + i * se))) for i in range(sn)]
        if any(self.sections[0].values()):
            raise ValueError('nonzero null section')
        strings = self.section_data(self.sections[ss])
        if self.sections[ss]['type'] != 3:
            raise ValueError('invalid section names')
        for s in self.sections:
            s['name'] = self.string(strings, s['nameoff'])
            if s['type'] != 8:
                self.section_data(s)
            if s['align'] and s['align'] & (s['align'] - 1):
                raise ValueError('non-power-of-two section alignment')
        self.programs = []
        if pn:
            if pe != 32 or pn > 32:
                raise ValueError('invalid program table')
            self.read(po, pn * pe)
            for i in range(pn):
                self.programs.append(dict(zip(('type','offset','vaddr','paddr','filesz','memsz','flags','align'),
                                               self.unpack('<8I', po + i * pe))))
        if expected_type == 2 and not self.programs:
            raise ValueError('missing load segments')
        self.symbols = {}
        for idx, s in enumerate(self.sections):
            if s['type'] == 2:
                if s['entsize'] != 16 or s['size'] % 16 or s['size'] > 1048576:
                    raise ValueError('invalid symbol table')
                st = self.index(s['link'])
                if st['type'] != 3:
                    raise ValueError('invalid symbol names')
                strings = self.section_data(st)
                result = []
                for off in range(s['offset'], s['offset'] + s['size'], 16):
                    name, value, size, info, other, section = self.unpack('<IIIBBH', off)
                    result.append({'name': self.string(strings, name), 'value': value,
                                   'size': size, 'info': info, 'other': other, 'section': section})
                self.symbols[idx] = result

    def read(self, offset, size):
        if offset < 0 or size < 0 or offset > len(self.data) or size > len(self.data) - offset:
            raise ValueError('ELF range outside file')
        return self.data[offset:offset + size]

    def unpack(self, fmt, offset):
        return struct.unpack(fmt, self.read(offset, struct.calcsize(fmt)))

    def section_data(self, section):
        return self.read(section['offset'], section['size'])

    def index(self, index):
        if not 0 <= index < len(self.sections):
            raise ValueError('ELF section index outside table')
        return self.sections[index]

    @staticmethod
    def string(data, offset):
        if not 0 <= offset < len(data):
            raise ValueError('ELF string offset outside table')
        end = data.find(b'\0', offset)
        if end < 0:
            raise ValueError('unterminated ELF string')
        return data[offset:end].decode('ascii')
