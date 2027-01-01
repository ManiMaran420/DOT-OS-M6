#!/usr/bin/env python3
"""Verify final package from its actual bytes, including Android recovery footer."""
import sys,pathlib,zipfile,struct,hashlib,tempfile,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from ota_common import *
base,out,report=map(pathlib.Path,sys.argv[1:])
import json
r=json.loads(report.read_text())
validate_base(base)
with zipfile.ZipFile(base) as b,zipfile.ZipFile(out) as z:
 require(len(z.namelist())==len(MEMBERS) and set(z.namelist())==MEMBERS,"Wrong members")
 require(z.testzip() is None,"CRC failure")
 for name in MEMBERS-{'system.new.dat',SCRIPT}:require(b.read(name)==z.read(name),"Changed "+name)
 require(z.read(SCRIPT).decode()==EXPECTED_SCRIPT.replace('v0.6 TEST','v0.7 TEST'),"Unexpected script")
 with z.open('system.new.dat') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==r['image_sha256'],"Image mismatch")
 cert=z.read('META-INF/com/android/otacert')
with tempfile.TemporaryDirectory() as d:
 d=pathlib.Path(d);(d/'cert').write_bytes(cert)
 with out.open('rb') as f:
  f.seek(-6,2);start,mark,size=struct.unpack('<HHH',f.read(6))
  require(mark==65535 and 6<start<=size,"Invalid footer")
  f.seek(-size-22,2);eocd=f.read(22);require(eocd[:4]==b'PK\x05\x06' and struct.unpack('<H',eocd[-2:])[0]==size,"Invalid EOCD")
  f.seek(-start,2);(d/'sig').write_bytes(f.read(start-6));f.seek(0)
  with (d/'content').open('wb') as w:
   left=out.stat().st_size-size-2
   while left:
    chunk=f.read(min(left,1024*1024));require(chunk,"Truncated");w.write(chunk);left-=len(chunk)
 # Use the exact embedded certificate, not an arbitrary supplied cert.
 run('openssl','cms','-verify','-binary','-inform','DER','-in',str(d/'sig'),'-content',str(d/'content'),'-certfile',str(d/'cert'),'-nointern','-noverify','-out','/dev/null')
print(json.dumps(dict(sha256=sha(out),size=out.stat().st_size,members=sorted(MEMBERS),crc="pass",signature="pass against base embedded public test certificate",system_image=r['image_sha256'],hardware="not tested"),indent=2))
