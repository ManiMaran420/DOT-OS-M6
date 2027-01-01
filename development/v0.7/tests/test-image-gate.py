"""Synthetic ext4 regression: accept a single APK content replacement, reject other changes."""
import os,pathlib,subprocess,sys,tempfile,unittest,shutil,json
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.t=pathlib.Path(self.tmp.name);self.base=self.t/'base.img';self.target=self.t/'new.img'
  root=self.t/'root';(root/'app/DOTHome').mkdir(parents=True)
  (root/'app/DOTHome/DOTHome.apk').write_bytes(b'old');(root/'keep').write_bytes(b'keep')
  subprocess.run(['mke2fs','-q','-t','ext4','-F','-d',str(root),str(self.base),'8192'],check=True,capture_output=True)
  shutil.copyfile(self.base,self.target);self.new=self.t/'input';self.new.write_bytes(b'new')
  self.debug('rm /app/DOTHome/DOTHome.apk');self.debug('write '+str(self.new)+' /app/DOTHome/DOTHome.apk')
  # mke2fs -d imports the current runner's uid/gid.
  self.debug('set_inode_field /app/DOTHome/DOTHome.apk uid '+str(os.getuid()))
  self.debug('set_inode_field /app/DOTHome/DOTHome.apk gid '+str(os.getgid()))
  self.debug('set_inode_field /app/DOTHome/DOTHome.apk mode 0100644')
 def tearDown(self):self.tmp.cleanup()
 def debug(self,cmd):subprocess.run(['debugfs','-w','-R',cmd,str(self.target)],check=True,capture_output=True)
 def verify(self):return subprocess.run([sys.executable,str(ROOT/'tests/compare-images.py'),str(self.base),str(self.target)],capture_output=True,text=True)
 def test_single_apk(self):
  r=self.verify();self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['changed'],['/app/DOTHome/DOTHome.apk'])
 def test_unrelated_file(self):
  self.debug('rm /keep');self.assertNotEqual(self.verify().returncode,0)
 def test_metadata(self):
  self.debug('set_inode_field /app/DOTHome/DOTHome.apk mode 0100777');self.assertNotEqual(self.verify().returncode,0)
 def test_xattr(self):
  self.debug('ea_set /keep user.test changed');self.assertNotEqual(self.verify().returncode,0)
if __name__=='__main__':unittest.main()
