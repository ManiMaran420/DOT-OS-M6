#!/usr/bin/env python3
"""Build a test-key signed, system-only OTA from the exact v0.5 image.
Offline package only. No device writes. This key is public; do not use for production.
Arguments: v05.zip v06.img AOSP-testkey.pk8 output.zip
"""
import pathlib,sys,zipfile,subprocess,struct,tempfile,shutil,json
import hashlib
def sha(p):
 with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
EXPECTED="a5c366c62009ed9430c782cd14d12faca57cda9ee0e0eb59a91432a9455b1f80"
base,img,key,out=map(pathlib.Path,sys.argv[1:])
assert sha(base)==EXPECTED
expected=json.loads((pathlib.Path(__file__).parent.parent/'build/system-report.json').read_text())['image_sha256']
assert sha(img)==expected
assert not out.exists()
with tempfile.TemporaryDirectory() as tmp:
 t=pathlib.Path(tmp)
 with zipfile.ZipFile(base) as old,zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=False) as z:
  for i in old.infolist():
   if i.filename=='system.new.dat': z.write(img,i.filename)
   elif i.filename=='META-INF/com/google/android/updater-script':
    script=old.read(i).replace(b'DOT OS M6 RAM-250 candidate',b'DOT OS M6 v0.6 TEST - system only');z.writestr(i.filename,script)
   else:z.writestr(i.filename,old.read(i))
  cert=t/'cert.pem';cert.write_bytes(old.read('META-INF/com/android/otacert'))
 pem=t/'key.pem'
 subprocess.run(['openssl','pkey','-inform','DER','-in',str(key),'-out',str(pem)],check=True)
 assert subprocess.check_output(['openssl','pkey','-in',str(pem),'-pubout'])==subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'])
 content=t/'content';sig=t/'sig'
 with out.open('rb') as f,content.open('wb') as w:
  left=out.stat().st_size-2
  while left:
   b=f.read(min(left,1024*1024));assert b;w.write(b);left-=len(b)
  assert f.read()==b'\x00\x00'
 subprocess.run(['openssl','cms','-sign','-binary','-md','sha1','-noattr','-in',str(content),'-signer',str(cert),'-inkey',str(pem),'-outform','DER','-out',str(sig)],check=True)
 data=sig.read_bytes();prefix=b'signed by SignApk\0';size=len(prefix)+len(data)+6
 assert size<65536 and b'PK\x05\x06' not in prefix+data
 with out.open('r+b') as f:
  f.seek(-2,2);f.write(struct.pack('<H',size)+prefix+data+struct.pack('<HHH',len(data)+6,65535,size))
 subprocess.run(['openssl','cms','-verify','-binary','-inform','DER','-in',str(sig),'-content',str(content),'-noverify','-out','/dev/null'],check=True)
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  import hashlib
  with z.open('system.new.dat') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
 print('TESTKEY UNTESTED OTA:',out,sha(out))
