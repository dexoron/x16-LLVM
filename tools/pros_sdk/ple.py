"""Independent PLE v1 output verifier, with no ELF parser dependencies."""

def validate_ple(data):
    def word(offset, width=2):
        if offset + width > len(data): raise ValueError('truncated PLE')
        return int.from_bytes(data[offset:offset+width], 'little')
    if len(data) < 0x1060 or data[:4] != b'PLE\x01': raise ValueError('invalid PLE header')
    if [word(x) for x in (4,6,10,12,14)] != [1,0,0,0xfffe,1]:
        raise ValueError('unsupported PLE layout')
    if word(0x1040) != 0: raise ValueError('invalid PLE segment ID')
    offset, size, entry = word(0x1042,4), word(0x1046), word(8)
    if offset != 0x1050 or len(data) != offset + size or not 0x10 <= entry < size <= 0xe000:
        raise ValueError('invalid PLE payload/entry')
    if any(data[offset:offset+16]) or any(data[0x1048:0x1050]):
        raise ValueError('nonzero reserved PLE bytes')
    if b'\0' not in data[16:48] or b'\0' not in data[48:64]:
        raise ValueError('unterminated PLE metadata')
    arena = (len(data)+15)//16 + (word(12)>>4) + 1
    if arena > 0x7000 or offset//16 + 0x1000 > arena:
        raise ValueError('PLE loader allocation overflow')
    return {'payload_offset': offset, 'payload_size': size, 'entry': entry,
            'loader_arena_paragraphs': arena}
