#!/usr/bin/env python3
"""Local-only release gate; never uploads, signs production firmware, or writes devices."""
import argparse, json, pathlib, os, sys, tempfile, zipfile, shutil, subprocess
from ota_common import BASE, BASE_IMAGE, SIZE, require, sha, validate_base
ROOT=pathlib.Path(__file__).resolve().parents[1]
def run(*a):
 return subprocess.check_output([sys.executable,*map(str,a)],text=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--base',required=True,type=pathlib.Path)
 p.add_argument('--out',required=True,type=pathlib.Path,help="New private output directory")
 mode=p.add_mutually_exclusive_group(required=True)
 mode.add_argument('--verify',type=pathlib.Path,help="Previously built v0.7 TEST OTA")
 mode.add_argument('--test-key',type=pathlib.Path,help="Rebuild using the matching public Android test key")
 a=p.parse_args(); require(not sys.flags.optimize,"Run without -O")
 require(os.environ.get('BUILD_TOOLS'),"Set BUILD_TOOLS for signed APK verification")
 validate_base(a.base)
 out=a.out.resolve();require(not out.exists(),"Output directory already exists")
 out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
  t=pathlib.Path(tmp); report=t/'system-report.json'; base=t/'base.img'; image=t/'system.img'
  apk=ROOT/'build/DOT-Home-v0.7.apk'
  print(run(ROOT/'tests/verify-catalog.py'),end='')
  print(run(ROOT/'tests/test_ota.py'),end='')
  if a.verify:
   ota=a.verify.resolve()
   expected=json.loads((ROOT/'build/ota-report.json').read_text())
   require(sha(ota)==expected['sha256'],"Wrong canonical v0.7 candidate")
   report.write_bytes((ROOT/'build/system-report.json').read_bytes())
   for zpath,dest in [(a.base,base),(ota,image)]:
    with zipfile.ZipFile(zpath) as z,z.open("system.new.dat") as src,dest.open('xb') as dst:shutil.copyfileobj(src,dst)
  else:
   ota=t/'DOT-OS-M6-v0.7-REBUILD-TESTKEY-UNTESTED.zip'
   print(run(ROOT/'tools/build-system.py',a.base,apk,image,'--base-image',base,'--report',report),end='')
   print(run(ROOT/'tools/pack-ota.py',a.base,image,report,a.test_key,ota),end='')
  require(sha(base)==BASE_IMAGE and image.stat().st_size==SIZE,"Image mismatch")
  for img in (base,image):subprocess.run(['e2fsck','-fn',str(img)],check=True,capture_output=True)
  comparison=json.loads(run(ROOT/'tests/compare-images.py',base,image))
  r=json.loads(report.read_text())
  require(comparison['apk_sha256']==r['apk_sha256']==sha(apk),"Published APK mismatch")
  require(comparison['image_sha256']==r['image_sha256'],"Image mismatch")
  verified=json.loads(run(ROOT/'tests/check-ota.py',a.base,ota,report))
  summary=dict(ota=verified,comparison=comparison,apk_sha256=sha(apk),base_ota_sha256=BASE,hardware="not tested",mode="verify" if a.verify else "rebuild")
  stage=t/'final';stage.mkdir()
  (stage/'release-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
  shutil.copyfile(report,stage/'system-report.json')
  if not a.verify:ota.rename(stage/ota.name)
  stage.rename(out)
 print("Offline release gate PASS:",out)
if __name__=='__main__':main()
