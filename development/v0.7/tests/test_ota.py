import hashlib,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import ota_common as c
class Test(unittest.TestCase):
 def check_fixture(self,rows,script=c.EXPECTED_SCRIPT,extra=None,wrong_hash=False):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fake.zip'
   with zipfile.ZipFile(p,'w') as z:
    for m in c.MEMBERS:z.writestr(m, {'system.new.dat':b'0'*8192,'system.transfer.list':rows,c.SCRIPT:script}.get(m,b''))
    if extra:z.writestr(extra,b'')
   with patch.object(c,'BASE','bad' if wrong_hash else c.sha(p)),patch.object(c,'SIZE',8192):
    # Firmware header stays 256000; reduced fixture serves only parser tests.
    c.validate_base(p)
 def test_valid(self):self.check_fixture('4\n256000\n0\n0\nnew 2,0,1\nnew 2,1,2\n')
 def test_wrong_hash(self):
  with self.assertRaises(ValueError):self.check_fixture('4\n256000\n0\n0\nnew 2,0,2\n',wrong_hash=True)
 def test_gap(self):
  with self.assertRaises(ValueError):self.check_fixture('4\n256000\n0\n0\nnew 2,1,2\n')
 def test_boot(self):
  with self.assertRaises(ValueError):self.check_fixture('4\n256000\n0\n0\nnew 2,0,2\n',extra='boot.img')
 def test_script(self):
  with self.assertRaises(ValueError):self.check_fixture('4\n256000\n0\n0\nnew 2,0,2\n',script='format("/data");')
 def test_partial(self):
  with self.assertRaises(ValueError):self.check_fixture('4\n256000\n0\n0\nnew 2,0,1\n')
if __name__=='__main__':unittest.main()
