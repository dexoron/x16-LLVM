"""Host rejection tests exercise the converter past its manifest hash gate."""
import copy
import hashlib
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from pros_sdk.common import FLAGS, ROOT, VERSIONS, check_tools, run
from pros_sdk.convert import convert
from pros_sdk.elf import ELF

class SDKTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(dir=ROOT / 'build')
        cls.out = Path(cls.temp.name)
        cls.ple = cls.out / 'hello.ple'
        run([ROOT / 'tools/pros-clang', '--pros-save-temps', ROOT / 'examples/hello-c/main.c', '-o', cls.ple],
            capture_output=True, text=True)
        cls.data = cls.ple.with_suffix('.elf').read_bytes()
        cls.manifest = json.loads(cls.ple.with_suffix('.link.json').read_text())
        cls.elf = ELF(cls.data)

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def manifest_for(self, data):
        manifest = copy.deepcopy(self.manifest)
        manifest['elf_sha256'] = hashlib.sha256(data).hexdigest()
        return manifest

    def rejects(self, data):
        with self.assertRaises((ValueError, UnicodeError)):
            convert(data, self.manifest_for(data))

    def changed(self, offset, fmt, value):
        data = bytearray(self.data)
        struct.pack_into(fmt, data, offset, value)
        return data

    def section_offset(self, name):
        shoff = struct.unpack_from('<I', self.data, 32)[0]
        index = next(i for i,s in enumerate(self.elf.sections) if s['name'] == name)
        return shoff + index * 40

    def test_baseline(self):
        tools = check_tools()
        ir = run(['clang', *FLAGS, '-S', '-emit-llvm', ROOT / 'examples/hello-c/main.c', '-o', '-'],
                 capture_output=True, text=True).stdout
        self.assertIn('target datalayout = "' + VERSIONS['data_layout'] + '"', ir)
        self.assertIn('target triple = "' + VERSIONS['target'] + '"', ir)
        self.assertIn('23.1.5', tools['clang']['version'])

    def test_independent_ple_parser(self):
        # Deliberately does not use ELF/converter parsing helpers.
        b = self.ple.read_bytes()
        self.assertEqual(b[:4], b'PLE\x01')
        self.assertEqual(int.from_bytes(b[4:6], 'little'), 1)
        self.assertEqual([int.from_bytes(b[x:x+2], 'little') for x in (6,8,10,12,14)], [0,16,0,65534,1])
        self.assertEqual(b[0x1040:0x1042], b'\0\0')
        offset = int.from_bytes(b[0x1042:0x1046], 'little')
        size = int.from_bytes(b[0x1046:0x1048], 'little')
        self.assertEqual(offset, 0x1050)
        self.assertEqual(len(b), offset + size)
        self.assertEqual(b[offset:offset+16], bytes(16))
        for s in self.elf.sections:
            if s['flags'] & 2 and s['type'] == 8:
                self.assertEqual(b[offset+s['addr']:offset+s['addr']+s['size']], bytes(s['size']))

    def test_headers(self):
        for off, fmt, val in ((0,'B',0),(4,'B',2),(5,'B',2),(7,'B',3),(16,'H',3),
                              (18,'H',62),(24,'I',0),(24,'I',17),(32,'I',0xffffffff),
                              (42,'H',31),(44,'H',65535),(46,'H',39),(48,'H',65535),(50,'H',65535)):
            with self.subTest(offset=off, value=val): self.rejects(self.changed(off,'<'+fmt,val))
        for n in (0,1,16,51,52,100,len(self.data)-1):
            with self.subTest(length=n): self.rejects(self.data[:n])

    def test_program_mappings(self):
        po = struct.unpack_from('<I', self.data, 28)[0]
        for delta,val in ((0,2),(4,0xffffffff),(8,0),(12,0x10000),(16,0xffffffff),(20,1),(24,7),(28,3)):
            with self.subTest(field=delta): self.rejects(self.changed(po+delta,'<I',val))

    def test_section_mappings(self):
        so = self.section_offset('.text')
        for delta,val in ((0,0xffffffff),(4,8),(8,7),(12,0),(12,0xdfff),(16,0xffffffff),
                          (20,0xffffffff),(32,3),(32,4096)):
            with self.subTest(field=delta, value=val): self.rejects(self.changed(so+delta,'<I',val))
        # Give rodata the same address as text, even though its own bytes remain valid.
        self.rejects(self.changed(self.section_offset('.rodata')+12,'<I',16))

    def test_relocations(self):
        r = next(s for s in self.elf.sections if s['type'] == 9 and s['size'])
        original_info = struct.unpack_from('<I',self.data,r['offset']+4)[0]
        for val in ((original_info & ~255)|255, (0xffffff << 8)|1):
            self.rejects(self.changed(r['offset']+4,'<I',val))
        self.rejects(self.changed(r['offset'],'<I',0xe000))
        for pos in range(r['offset'],r['offset']+r['size'],8):
            place, info = struct.unpack_from('<II',self.data,pos)
            target = self.elf.sections[r['info']]
            off = target['offset'] + place - target['addr']
            if info & 255 == 2:
                self.rejects(self.changed(off,'<I',0x7fffffff))
                self.rejects(self.changed(off-1,'B',0x90))
                break
        else: self.fail('missing PC32 fixture')
        for s in self.elf.sections:
            if s['type'] == 9:
                self.rejects(self.changed(self.section_offset(s['name'])+24,'<I',65535))

    def test_manifest_required(self):
        for key in ('schema','inputs','profile','script_sha256','elf_sha256','relocations'):
            manifest = copy.deepcopy(self.manifest)
            del manifest[key]
            with self.subTest(key=key), self.assertRaises(ValueError): convert(self.data,manifest)

    def test_determinism_and_mutation_fuzz(self):
        a = convert(self.data,self.manifest)
        self.assertEqual(a,convert(self.data,self.manifest))
        rng = random.Random(386)
        for _ in range(250):
            data = bytearray(self.data)
            for _ in range(rng.randint(1,4)):
                off = rng.randrange(len(data)); data[off] ^= rng.randrange(1,256)
            # Some mutations change valid integer literals. Acceptance does not
            # prove program semantics; all parser failures must be bounded errors.
            try: convert(data,self.manifest_for(data))
            except (ValueError, UnicodeError): pass

    def command_fails(self, args):
        p = subprocess.run([str(ROOT / 'tools/pros-clang'), *map(str,args)], capture_output=True,text=True)
        self.assertNotEqual(p.returncode,0,p.stdout+p.stderr)

    def test_driver_rejections(self):
        for flag in ('-march=i686','-m32','-fPIC','-flto','-Wl,-T,evil.ld','-lhost','--sysroot=/','-funknown-option'):
            with self.subTest(flag=flag): self.command_fails([flag,ROOT / 'examples/hello-c/main.c','-o',self.out/'bad.ple'])
        host = self.out / 'host.o'
        run(['clang','-c',ROOT/'examples/hello-c/main.c','-I',ROOT/'include','-o',host])
        self.command_fails([host,'-o',self.out/'bad.ple'])
        self.assertFalse((self.out/'bad.ple').exists())

    def test_source_features(self):
        for n,body in enumerate(('float f(float x) {return x+1;}',
                                 '_Thread_local int value;',
                                 'void f(void) {__asm__("nop");}',
                                 'void *f(void) {return (void *)1234;}')):
            source = self.out / f'bad{n}.c'; source.write_text(body)
            with self.subTest(source=body): self.command_fails(['-c',source,'-o',self.out/'bad.o'])

    def test_failed_conversion_preserves_output(self):
        path = self.out / 'preserved.ple'; path.write_bytes(b'old output')
        bad = self.out / 'bad.elf'; bad.write_bytes(self.changed(24,'<I',0))
        m = self.out / 'bad.json'; m.write_text(json.dumps(self.manifest_for(bad.read_bytes())))
        p = subprocess.run([str(ROOT/'tools/pros-elf2ple'),'--elf',str(bad),'--manifest',str(m),
                            '--output',str(path),'--report',str(self.out/'report.json')],capture_output=True)
        self.assertNotEqual(p.returncode,0)
        self.assertEqual(path.read_bytes(),b'old output')

    def test_compile_modes_response_and_dependencies(self):
        source = ROOT/'examples/hello-c/main.c'
        response = self.out/'compile.rsp'
        obj = self.out/'response.o'; dep = self.out/'response.d'
        response.write_text(f'-O2 -MMD -MF "{dep}" -c "{source}" -o "{obj}"')
        run([ROOT/'tools/pros-clang','@'+str(response)],capture_output=True)
        self.assertTrue(obj.exists() and dep.exists())
        self.assertTrue(Path(str(obj)+'.pros.json').exists())
        for mode,suffix in (('-E','.i'),('-S','.s')):
            target=self.out/('source'+suffix)
            run([ROOT/'tools/pros-clang',mode,source,'-o',target],capture_output=True)
            self.assertTrue(target.stat().st_size)

    def test_cxx_opt_in_and_constructor_validation(self):
        sources=[ROOT/'examples/cxx-basic/main.cpp',ROOT/'examples/cxx-basic/other.cpp']
        ple=self.out/'cxx.ple'
        command=[str(ROOT/'tools/pros-clang++'),'-O2',*map(str,sources),'-o',str(ple)]
        rejected=subprocess.run(command,capture_output=True,text=True)
        self.assertNotEqual(rejected.returncode,0)
        run([ROOT/'tools/pros-clang++','--pros-experimental-cxx','-O2','--pros-save-temps',*sources,'-o',ple],capture_output=True)
        data=ple.with_suffix('.elf').read_bytes()
        manifest=json.loads(ple.with_suffix('.link.json').read_text())
        elf=ELF(data)
        init=next(x for x in elf.sections if x['name']=='.init_array')
        self.assertEqual(init['size'],12)
        self.assertTrue(convert(data,manifest)[0])
        broken=bytearray(data)
        struct.pack_into('<I',broken,init['offset'],0)
        manifest['elf_sha256']=hashlib.sha256(broken).hexdigest()
        with self.assertRaises(ValueError): convert(broken,manifest)

    def test_heap_boundary_symbol_validation(self):
        table_index,table=next(iter(self.elf.symbols.items()))
        idx=next(i for i,sym in enumerate(table) if sym['name']=='__heap_end')
        offset=self.elf.sections[table_index]['offset']+16*idx+4
        self.rejects(self.changed(offset,'<I',0xe001))

    def test_reject_cxx_unsupported_features(self):
        for n,body in enumerate(('int f(){throw 1;}', 'float f(float x){return x+1;}')):
            source=self.out/f'bad-cxx{n}.cpp'
            source.write_text(body)
            result=subprocess.run([str(ROOT/'tools/pros-clang++'),'--pros-experimental-cxx',
                                   '-c',str(source),'-o',str(self.out/'bad-cxx.o')],capture_output=True)
            self.assertNotEqual(result.returncode,0)

    def test_environment_include_isolation(self):
        (self.out/'host_only.h').write_text('#define HOST_ONLY 123\n')
        source=self.out/'contamination.c'
        source.write_text('#include <host_only.h>\nint x=HOST_ONLY;\n')
        env=dict(os.environ, CPATH=str(self.out), C_INCLUDE_PATH=str(self.out))
        result=subprocess.run([str(ROOT/'tools/pros-clang'),'-c',str(source),'-o',str(self.out/'leak.o')],
                              capture_output=True,text=True,env=env)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('host_only.h',result.stderr)

if __name__ == '__main__': unittest.main()
