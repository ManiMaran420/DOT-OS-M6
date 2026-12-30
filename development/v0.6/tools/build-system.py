#!/usr/bin/env python3
"""Build a private, offline DOT system candidate from the verified v0.5 OTA."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess,tempfile,zipfile
BASE='a5c366c62009ed9430c782cd14d12faca57cda9ee0e0eb59a91432a9455b1f80'
REMOVE=['PrintRecommendationService','GoogleJapanese','KoreanInputmethod','PinyinIME']
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(*a):
 r=subprocess.run(a,check=True,capture_output=True,text=True);return r.stdout+r.stderr
def debug(img,cmd,write=False):return run('debugfs',*(['-w'] if write else []),'-R',cmd,str(img))
def children(img,path):
 for row in debug(img,'ls -p '+path).splitlines():
  a=row.split('/')
  if len(a)>=7 and a[1].isdigit() and a[5] not in ('.','..'):
   assert re.fullmatch(r'[A-Za-z0-9._+@-]+',a[5]),a
   yield a[5],int(a[2],8)
def rem(img,path):
 import stat
 for name,mode in list(children(img,path)):
  p=path+'/'+name
  if stat.S_ISDIR(mode):rem(img,p)
  else:debug(img,'rm '+p,True)
 debug(img,'rmdir '+path,True)
 assert 'File not found' in debug(img,'stat '+path),path
def main():
 p=argparse.ArgumentParser();p.add_argument('ota',type=pathlib.Path);p.add_argument('apk',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--keep-keyboards',action='store_true');a=p.parse_args()
 assert sha(a.ota)==BASE,'Wrong v0.5 OTA'
 with zipfile.ZipFile(a.ota) as z,z.open('system.new.dat') as i,a.output.open('xb') as o:
  assert z.getinfo('system.new.dat').file_size==1048576000
  shutil.copyfileobj(i,o)
 before=run('e2fsck','-fn',str(a.output))
 removed=REMOVE[:1] if a.keep_keyboards else REMOVE
 for name in removed:rem(a.output,'/app/'+name)
 with tempfile.TemporaryDirectory() as d:
  t=pathlib.Path(d);label=t/'label';apk=t/'home.apk';shutil.copyfile(a.apk,apk)
  debug(a.output,'ea_get -f '+str(label)+' /app/DOTLauncher/DOTLauncher.apk security.selinux')
  assert label.read_bytes().rstrip(b'\0')==b'u:object_r:system_file:s0'
  debug(a.output,'mkdir /app/DOTHome',True);debug(a.output,'write '+str(apk)+' /app/DOTHome/DOTHome.apk',True)
  for path,mode in [('/app/DOTHome','040755'),('/app/DOTHome/DOTHome.apk','0100644')]:
   for k,v in [('uid','0'),('gid','0'),('mode',mode)]:debug(a.output,'set_inode_field '+path+' '+k+' '+v,True)
   debug(a.output,'ea_set -f '+str(label)+' '+path+' security.selinux',True)
   info=debug(a.output,'stat '+path);assert 'User:     0   Group:     0' in info and ('0755' if path.endswith('DOTHome') else '0644') in info and 'u:object_r:system_file:s0' in info,info
  dest=t/'dump';debug(a.output,'dump /app/DOTHome/DOTHome.apk '+str(dest));assert sha(dest)==sha(a.apk)
 # Zero freed blocks if standard tool is available; never alter allocated blocks.
 zero=False
 if shutil.which('zerofree'):
  run('zerofree',str(a.output));zero=True
 after=run('e2fsck','-fn',str(a.output));assert a.output.stat().st_size==1048576000
 print(json.dumps({'base':BASE,'image_sha256':sha(a.output),'apk_sha256':sha(a.apk),'removed':removed,'zero_free_blocks':zero,'before':before,'after':after,'device_test':'not run'},indent=2))
if __name__=='__main__':main()
