#!/usr/bin/env python3
"""Independent translation units and Python integer oracle, all optimization levels."""
import argparse
import json
from pathlib import Path
import random
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tests/harness'))
from pros_sdk.common import VERSIONS, record, check_isa, run
from run_guest import execute

def oracle_source():
    rng = random.Random(160386)
    unsigned = [(0,1),(1,1),(2**64-1,1),(2**64-1,2**32-1),
                (2**63,2**32),(2**32+7,2**32+1),(2**64-1,2**63+1)]
    unsigned += [(rng.getrandbits(64), rng.getrandbits(64) or 1) for _ in range(48)]
    signed = [(-2**63,1),(-2**63,7),(2**63-1,-1),(-17,5),(17,-5)]
    signed += [(rng.randrange(-2**63,2**63), rng.randrange(-2**63,2**63) or 1) for _ in range(48)]
    lines = ['#include <stdint.h>', 'extern uint64_t unsigned_div(uint64_t,uint64_t), unsigned_mod(uint64_t,uint64_t);',
             'extern int64_t signed_div(int64_t,int64_t), signed_mod(int64_t,int64_t);', 'int numeric_tests(void) {']
    for a,b in unsigned:
        lines += [f'if (unsigned_div({a}ULL,{b}ULL)!={a//b}ULL || unsigned_mod({a}ULL,{b}ULL)!={a%b}ULL) return 1;']
    def literal(n):
        return '(-9223372036854775807LL-1)' if n == -2**63 else f'({n}LL)'
    for a,b in signed:
        q = abs(a)//abs(b) * (-1 if (a<0) != (b<0) else 1)
        r = a-q*b
        lines += [f'if (signed_div({literal(a)},{literal(b)})!={literal(q)} || signed_mod({literal(a)},{literal(b)})!={literal(r)}) return 2;']
    return '\n'.join(lines + ['return 0;', '}'])

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--opts', nargs='+', default=['O0','O1','O2','O3','Os','Oz'])
    p.add_argument('--emulator', choices=['qemu','bochs'], default='qemu')
    p.add_argument('--bochs', type=Path)
    a = p.parse_args()
    results = []
    for opt in a.opts:
        out = ROOT / 'test-results' / ('abi-' + opt + '-' + a.emulator)
        out.mkdir(parents=True, exist_ok=True)
        numeric = out / 'numeric.c'
        numeric.write_text(oracle_source())
        objs = []
        adapter = out / 'interop.o'
        run(['nasm','-f','elf32',ROOT/'tests/abi/interop.asm','-o',adapter])
        check_isa(adapter)
        Path(str(adapter)+'.pros.json').write_text(json.dumps({
            'schema': 0, 'target': VERSIONS['target'], 'object': record(adapter),
            'reviewed_test_adapter': record(ROOT/'tests/abi/interop.asm')}))
        objs.append(adapter)
        for source in (ROOT / 'tests/abi/main.c', ROOT / 'tests/abi/callee.c', numeric):
            obj = out / (source.stem + '.o')
            run([ROOT / 'tools/pros-clang', '-' + opt, '-c', source, '-o', obj])
            objs.append(obj)
        ple = out / 'abi.ple'
        run([ROOT / 'tools/pros-clang', '--pros-save-temps', *objs, '-o', ple])
        result = execute(ple, out / 'guest', a.emulator, 45, ROOT.parent / 'x16-PRos',
                         a.bochs.resolve() if a.bochs else None)
        results.append({'optimization': opt, 'result': result['result']})
        if result['result'] != 'pass': raise SystemExit(1)
    print(json.dumps(results))
