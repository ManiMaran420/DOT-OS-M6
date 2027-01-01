#!/usr/bin/env python3
"""Verify the shipped envelope, keys, APK metadata and replicated files."""
import base64,hashlib,json,pathlib,subprocess,tempfile,re,os
base=pathlib.Path(__file__).resolve().parents[1]
repo=base.parents[1]
rawfile=base/'store/catalog.json';signed=base/'store/catalog.signed.json';pub=base/'store/catalog-public.pem'
env=json.loads(signed.read_text());raw=base64.b64decode(env['payload'],validate=True);sig=base64.b64decode(env['signature'],validate=True)
assert raw==rawfile.read_bytes()
pin=re.search(r'String PUB="([^"]+)"',(base/'src/org/dot/m6/home/Catalog.java').read_text())[1]
assert base64.b64decode(pin)==subprocess.check_output(['openssl','pkey','-pubin','-in',str(pub),'-outform','DER'])
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'sig';p.write_bytes(sig)
 def verify(data):return subprocess.run(['openssl','dgst','-sha256','-verify',str(pub),'-signature',str(p)],input=data,capture_output=True).returncode
 assert verify(raw)==0 and verify(raw+b' ')!=0
d=json.loads(raw);assert d['schema']==1 and d['device']=='fiio-m6' and d['revision']==2
assert len(d['apps'])==1
a=d['apps'][0];apk=base/'build/DOT-Home-v0.7.apk'
assert apk.stat().st_size==a['sizeBytes'];assert hashlib.sha256(apk.read_bytes()).hexdigest()==a['sha256']
assert a['package']=='org.dot.m6.home' and a['versionCode']==7 and a['minSdk']==24
assert a['url']=='https://raw.githubusercontent.com/ManiMaran420/DOT-OS-M6/main/appstore/apks/'+apk.name
for f in [rawfile,signed,pub,apk]:
 dest=repo/'appstore'/('apks' if f==apk else '')/f.name
 assert dest.read_bytes()==f.read_bytes(),dest
bt=os.environ.get('BUILD_TOOLS')
if bt:
 cert=subprocess.check_output([bt+'/apksigner','verify','--min-sdk-version','24','--print-certs',str(apk)],text=True)
 assert 'Signer #1 certificate SHA-256 digest: '+a['signerSha256'] in cert
 badging=subprocess.check_output([bt+'/aapt','dump','badging',str(apk)],text=True)
 assert "name='org.dot.m6.home' versionCode='7'" in badging and "sdkVersion:'24'" in badging
print('Signed catalog, pinned key, tamper rejection, duplicated files and digest: PASS; APK tooling '+('PASS' if bt else 'not configured'))
