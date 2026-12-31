import copy
import importlib.util
import json
import struct
import subprocess
import sys
import unittest
import zlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('efpga',ROOT/'tools/cli/efpga.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.p=json.loads((ROOT/'configs/small/gen1.yaml').read_text())
    def test_all_profiles(self):
        self.assertEqual(len(m.validate_catalog()),12)
    def test_lut_count(self):
        self.p['fabric']['reference_lut_count']+=1
        with self.assertRaises(ValueError): m.validate_profile(self.p)
    def test_wrong_id(self):
        self.p['product_id']='eFPGA-G2-S'
        with self.assertRaises(ValueError): m.validate_profile(self.p)
    def test_unknown_field(self):
        self.p['made_up']=True
        with self.assertRaises(ValueError): m.validate_profile(self.p)
    def test_boolean_not_integer(self):
        self.p['fabric']['rows']=True
        with self.assertRaises(ValueError): m.validate_profile(self.p)
    def test_target_list(self):
        self.p['host_interfaces_target']=['bad']
        with self.assertRaises(ValueError): m.validate_profile(self.p)
    def test_duplicate_key(self):
        text=(ROOT/'configs/small/gen1.yaml').read_text().replace('"rows": 8,','"rows": 999, "rows": 8,')
        with self.assertRaises(ValueError): m.load_json(text)
        with self.assertRaises(ValueError): m.load_json('{"a": {"b": 1, "b": 2}}')
        self.assertEqual(m.load_json('{"a": [{"b": 1}, {"b": 2}]}'),{'a':[{'b':1},{'b':2}]})
    def test_epu_roadmap(self):
        rows=json.loads((ROOT/'releases/compatibility/epu-targets.json').read_text())['generations']
        self.assertEqual([(r['core'],r['pro'],r['max']) for r in rows],[(32,128,256),(64,256,384),(128,512,768),(256,1024,1536)])

class PacketTests(unittest.TestCase):
    def test_roundtrip(self):
        for n in (0,0xffff,0x6996,0xaaaa):
            for reg in (False,True):
                p=m.pack_demo(n,reg); self.assertEqual(len(p),12)
                q=m.unpack_demo(p); self.assertEqual(int(q['lut'],16),n); self.assertEqual(q['registered'],reg)
    def test_parity(self):
        lut=0x6996
        for a in range(16): self.assertEqual((lut>>a)&1,bin(a).count('1')%2)
    def test_corruption(self):
        p=bytearray(m.pack_demo(0x6996));p[6]^=1
        with self.assertRaises(ValueError): m.unpack_demo(p)
    def test_truncated(self):
        with self.assertRaises(ValueError): m.unpack_demo(m.pack_demo(0)[:-1])
    def test_bad_flags(self):
        header=struct.pack('<4sBBH',b'EFPD',1,2,0)
        p=header+struct.pack('<I',zlib.crc32(header)&0xffffffff)
        with self.assertRaises(ValueError): m.unpack_demo(p)
    def test_non_integer_lut_message(self):
        for bad in ('zz','0x','1.5',''):
            r=subprocess.run([sys.executable,str(ROOT/'tools/cli/efpga.py'),'pack','--lut',bad,'--output','unused.demo'],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertIn(f"argument --lut: expected an integer such as 0x6996, got {bad!r}",r.stderr)
            self.assertNotIn('lambda',r.stderr)
    def test_bad_range(self):
        for v in (-1,65536,True):
            with self.assertRaises(ValueError): m.pack_demo(v)

if __name__=='__main__': unittest.main()
