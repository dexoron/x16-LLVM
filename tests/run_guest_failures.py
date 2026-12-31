#!/usr/bin/env python3
"""Known nonzero/timeout cases must fail; successful pros_exit must return natively."""
import argparse
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'tests/harness'))
from pros_sdk.common import run
from run_guest import execute

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--emulator',choices=['qemu','bochs'],default='qemu')
    p.add_argument('--bochs',type=Path)
    a=p.parse_args()
    cases = [('exit-zero','pros_exit(0);','pass',0),
             ('exit-nonzero','pros_exit(37);','incorrect-result',37),
             ('no-result','for (;;) {}','missing-result-or-timeout',None)]
    for name,body,expected,status in cases:
        out=ROOT/'test-results'/('failure-'+name+'-'+a.emulator)
        out.mkdir(parents=True,exist_ok=True)
        source=out/'case.c'
        source.write_text('#include <pros/startup.h>\nint pros_main(const char *args) {(void)args;'+body+'return 99;}\n')
        ple=out/'case.ple'
        run([ROOT/'tools/pros-clang',source,'-o',ple])
        result=execute(ple,out/'guest',a.emulator,15,ROOT.parent/'x16-PRos',
                       a.bochs.resolve() if a.bochs else None)
        assert result['result']==expected,(name,result)
        if status is not None:
            assert result['statuses']==[status,status] and result['native_returns']==2
    print('PASS: exit and known-failure classification')
