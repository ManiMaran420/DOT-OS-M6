#!/usr/bin/env python3
"""Sign catalog bytes using a user-held development or release RSA key."""
import sys,json,base64,subprocess
from pathlib import Path
src,key,out=map(Path,sys.argv[1:])
payload=src.read_bytes();doc=json.loads(payload)
assert doc["schema"]==1 and doc["device"]=="fiio-m6" and doc["revision"]>=1
sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(key)],input=payload)
out.write_text(json.dumps({'payload':base64.b64encode(payload).decode(),'signature':base64.b64encode(sig).decode()},separators=(',',':'))+'\n')
