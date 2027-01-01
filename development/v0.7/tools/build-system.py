#!/usr/bin/env python3
"""Replace exactly the v0.6 DOT Home APK offline. Never write a device."""
import argparse,pathlib,tempfile,shutil,json,subprocess
from ota_common import *
def debug(img,cmd,write=False):
 r=subprocess.run(["debugfs",*(["-w"] if write else []),"-R",cmd,str(img)],check=True,capture_output=True,text=True)
 return r.stdout+r.stderr
def check(img):
 r=subprocess.run(["e2fsck","-fn",str(img)],check=True,capture_output=True,text=True)
 return r.stdout+r.stderr
def main():
 p=argparse.ArgumentParser();p.add_argument('ota',type=pathlib.Path);p.add_argument('apk',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--base-image',type=pathlib.Path,required=True);p.add_argument('--report',type=pathlib.Path,required=True);a=p.parse_args()
 for target in [a.output,a.base_image,a.report]:require(not target.exists(),f"Output exists: {target}")
 validate_base(a.ota)
 with tempfile.TemporaryDirectory(dir=a.output.resolve().parent) as d:
  t=pathlib.Path(d);base=t/'base.img';img=t/'system.img';apk=t/'home.apk';old=t/'old.apk';label=t/'label';dest=t/'dump';path='/app/DOTHome/DOTHome.apk'
  # debugfs command parser is whitespace-sensitive.
  require(not any(c.isspace() for c in str(t)),"Use a workspace path without whitespace")
  with zipfile.ZipFile(a.ota) as z,z.open("system.new.dat") as src,base.open('xb') as f:shutil.copyfileobj(src,f)
  require(sha(base)==BASE_IMAGE,"Base system digest mismatch")
  before=check(base);shutil.copyfile(base,img);shutil.copyfile(a.apk,apk)
  debug(img,'dump '+path+' '+str(old));require(sha(old)=="290cda0b0618c345180086ae9258e6a6d7a306867d5db4ac5baa77ffb9462555","Wrong installed base APK")
  debug(img,'ea_get -f '+str(label)+' '+path+' security.selinux');require(label.read_bytes().rstrip(b'\0')==b'u:object_r:system_file:s0',"Wrong label")
  debug(img,'rm '+path,True);debug(img,'write '+str(apk)+' '+path,True)
  for k,v in [('uid','0'),('gid','0'),('mode','0100644')]:debug(img,'set_inode_field '+path+' '+k+' '+v,True)
  debug(img,'ea_set -f '+str(label)+' '+path+' security.selinux',True)
  debug(img,'dump '+path+' '+str(dest));require(sha(dest)==sha(a.apk),"APK replacement failed")
  info=debug(img,'stat '+path);require('0644' in info and 'User:     0   Group:     0' in info and 'u:object_r:system_file:s0' in info,"Wrong APK mode/owner/label")
  after=check(img);require(img.stat().st_size==SIZE,"Wrong image size")
  report=dict(base=BASE,base_image_sha256=BASE_IMAGE,image_sha256=sha(img),apk_sha256=sha(a.apk),changed=[path],before=before,after=after,device_test="not run")
  base.rename(a.base_image);img.rename(a.output);a.report.write_text(json.dumps(report,indent=2)+"\n")
if __name__=='__main__':main()
