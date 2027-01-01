#!/usr/bin/env python3
"""Create a public-test-key OTA candidate locally. No production trust or device writes."""
import argparse, tempfile, shutil, json, sys
from ota_common import *
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('image',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);p.add_argument('key',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
 validate_base(a.base)
 report=json.loads(a.report.read_text())
 require(report['base']==BASE and report['base_image_sha256']==BASE_IMAGE and report['image_sha256']==sha(a.image) and a.image.stat().st_size==SIZE,"Wrong build report or image")
 require(not a.output.exists(),"Output exists")
 with tempfile.TemporaryDirectory(dir=a.output.resolve().parent) as tmp:
  t=pathlib.Path(tmp);out=t/'ota.zip';cert=t/'cert.pem';pem=t/'key.pem';sig=t/'sig';content=t/'content'
  # Reconstruct the trusted base and independently compare every path before signing.
  original=t/'base.img'
  with zipfile.ZipFile(a.base) as old,old.open('system.new.dat') as source,original.open('xb') as dest:shutil.copyfileobj(source,dest)
  require(sha(original)==BASE_IMAGE,"Wrong base image")
  comparison=json.loads(run(sys.executable,str(pathlib.Path(__file__).resolve().parents[1]/'tests/compare-images.py'),str(original),str(a.image)))
  require(comparison['image_sha256']==report['image_sha256'] and comparison['apk_sha256']==report['apk_sha256'],"Comparison/report mismatch")
  require(comparison['apk_sha256']==sha(pathlib.Path(__file__).resolve().parents[1]/'build/DOT-Home-v0.7.apk'),"Candidate APK differs from published build")
  subprocess.run(['e2fsck','-fn',str(a.image)],check=True,capture_output=True)
  with zipfile.ZipFile(a.base) as old,zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=False) as z:
   for i in old.infolist():
    if i.filename=='system.new.dat':z.write(a.image,i.filename)
    elif i.filename==SCRIPT:z.writestr(i.filename,EXPECTED_SCRIPT.replace('v0.6 TEST','v0.7 TEST'))
    else:z.writestr(i.filename,old.read(i.filename))
   cert.write_bytes(old.read('META-INF/com/android/otacert'))
  run('openssl','pkey','-inform','DER','-in',str(a.key),'-out',str(pem))
  require(run('openssl','pkey','-in',str(pem),'-pubout')==run('openssl','x509','-in',str(cert),'-pubkey','-noout'),"OTA key does not match certificate")
  with out.open('rb') as f,content.open('wb') as w:
   left=out.stat().st_size-2
   while left:
    b=f.read(min(left,1024*1024));require(b,"Truncated ZIP");w.write(b);left-=len(b)
   require(f.read()==b'\x00\x00',"Unexpected comment")
  run('openssl','cms','-sign','-binary','-md','sha1','-noattr','-in',str(content),'-signer',str(cert),'-inkey',str(pem),'-outform','DER','-out',str(sig))
  data=sig.read_bytes();prefix=b'signed by SignApk\0';size=len(prefix)+len(data)+6
  require(size<65536 and b'PK\x05\x06' not in prefix+data,"Invalid signature footer")
  with out.open('r+b') as f:f.seek(-2,2);f.write(struct.pack('<H',size)+prefix+data+struct.pack('<HHH',len(data)+6,65535,size))
  run('openssl','cms','-verify','-binary','-inform','DER','-in',str(sig),'-content',str(content),'-noverify','-out','/dev/null')
  with zipfile.ZipFile(out) as z:
   require(set(z.namelist())==MEMBERS and z.testzip() is None,"Bad output ZIP")
   with z.open('system.new.dat') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==report['image_sha256'],"Wrong packaged image")
  out.rename(a.output)
 print('TESTKEY UNTESTED OTA:',a.output,sha(a.output))
if __name__=='__main__':main()
