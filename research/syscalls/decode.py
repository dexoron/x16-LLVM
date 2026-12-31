#!/usr/bin/env python3
from pathlib import Path
lines=Path('debug.log').read_text().splitlines()
labels=['pre_esi','pre_esp','eax','ebx','ecx','edx','esi','edi','ebp','esp']
segments=['flags','fs','gs','ds','es','ss','cs']
for line in lines:
    if len(line)!=109 or line[0] not in 'OFVK': continue
    print({'O':'INT 21h/AH=05h','F':'INT 22h/AH=04h','V':'BIOS INT 10h/AH=0Fh','K':'BIOS INT 16h/AH=01h'}[line[0]])
    p=1
    for label in labels:
        print(f'{label}={line[p:p+8]}',end=' ');p+=8
    print()
    for label in segments:
        print(f'{label}={line[p:p+4]}',end=' ');p+=4
    print()
