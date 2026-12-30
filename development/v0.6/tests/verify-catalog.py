#!/usr/bin/env python3
"""Offline catalog signature, tamper rejection and artifact verification."""
import base64,hashlib,json,pathlib,subprocess,tempfile
base=pathlib.Path(__file__).resolve().parents[1]
env=json.loads((base/'store/catalog.signed.json').read_text())
raw=base64.b64decode(env['payload']);sig=base64.b64decode(env['signature'])
with tempfile.TemporaryDirectory() as d:
 d=pathlib.Path(d);(d/'sig').write_bytes(sig)
 def verify(payload):return subprocess.run(['openssl','dgst','-sha256','-verify',str(base/'store/catalog-public.pem'),'-signature',str(d/'sig')],input=payload,capture_output=True).returncode
 assert verify(raw)==0;assert verify(raw+b' ')!=0
d=json.loads(raw);assert d['device']=='fiio-m6' and d['revision']==1
a=d['apps'][0];apk=base/'build/DOT-Home-v0.6.apk';assert apk.stat().st_size==a['sizeBytes'];assert hashlib.sha256(apk.read_bytes()).hexdigest()==a['sha256']
print('Catalog signature, tamper rejection, APK SHA-256 and length: PASS')
