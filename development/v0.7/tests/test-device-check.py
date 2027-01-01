"""Simulated ADB only: prove device guard, capacity parsing, and non-overwrite."""
import json, os, pathlib, subprocess, sys, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.t=pathlib.Path(self.tmp.name)
  adb=self.t/'adb'
  adb.write_text("""#!/usr/bin/env python3
import sys,os
args=sys.argv[1:]
if args[0]=='-s':args=args[2:]
assert args[0]=='shell'
a=args[1:]
if a==['getprop','ro.product.name']:print(os.getenv('MOCK_PRODUCT','m6'))
elif a==['getprop','ro.product.device']:print('smdk7270')
elif a[0]=='readlink':print('/dev/block/mmcblk0p12')
elif a==['cat','/sys/class/block/mmcblk0p12/size']:print(os.getenv('MOCK_SECTORS','2048000'))
elif a==['getprop','sys.boot_completed']:print('1')
else:print('mock output')
""")
  adb.chmod(0o755)
  self.env=dict(os.environ,PATH=str(self.t)+os.pathsep+os.environ['PATH'])
  self.out=self.t/'report.json'
 def tearDown(self):self.tmp.cleanup()
 def invoke(self):return subprocess.run([sys.executable,str(ROOT/'tools/device-check.py'),'--phase','candidate','--serial','mock','--out',str(self.out)],env=self.env,capture_output=True)
 def test_good(self):
  self.assertEqual(self.invoke().returncode,0)
  r=json.loads(self.out.read_text())
  self.assertEqual(r['system_capacity_bytes'],1048576000)
  self.assertEqual(r['system_capacity_gate'],'pass')
  self.assertEqual(r['manual_gates']['official_restore'],'unverified')
  self.assertNotEqual(self.invoke().returncode,0)
 def test_wrong_device(self):
  self.env['MOCK_PRODUCT']='m9'
  self.assertNotEqual(self.invoke().returncode,0);self.assertFalse(self.out.exists())
 def test_small_partition(self):
  self.env['MOCK_SECTORS']='2047999'
  self.assertEqual(self.invoke().returncode,0)
  self.assertEqual(json.loads(self.out.read_text())['system_capacity_gate'],'fail')
if __name__=='__main__':unittest.main()
