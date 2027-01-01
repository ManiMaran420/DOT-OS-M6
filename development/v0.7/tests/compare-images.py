#!/usr/bin/env python3
"""Prove all paths, content, permissions, owner and group preserved except DOT Home content."""
from dissect.extfs import ExtFS
import hashlib,stat,sys,json,subprocess,tempfile,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from ota_common import require,sha
def inv(path):
 d={}
 with open(path,'rb') as f:
  def scan(n,p):
   for t in n.iterdir():
    if t.filename in ('.','..'):continue
    q=p+'/'+t.filename;i=t.inode
    content=None
    if t.filetype==stat.S_IFDIR:scan(t,q)
    elif t.filetype in (stat.S_IFREG,stat.S_IFLNK):content=hashlib.sha256(t.open().read()).hexdigest()
    d[q]=dict(mode=i.i_mode,uid=i.i_uid+(i.i_uid_high<<16),gid=i.i_gid+(i.i_gid_high<<16),content=content)
  scan(ExtFS(f).root,'')
 return d
def xattrs(img,paths):
 with tempfile.TemporaryDirectory() as d:
  p=pathlib.Path(d)/'commands'
  if any('"' in q or '\n' in q or '\\' in q for q in paths):raise ValueError("Unsupported path")
  p.write_text(''.join(f'ea_list "{q}"\n' for q in sorted(paths)))
  r=subprocess.run(['debugfs','-f',str(p),img],check=True,capture_output=True,text=True)
  if any('not found' in s.lower() or 'error' in s.lower() for s in r.stderr.splitlines()):raise ValueError(r.stderr)
  return r.stdout
a,b=map(inv,sys.argv[1:])
require(set(a)==set(b),"Path changes")
changed=sorted(k for k in a if a[k]!=b[k])
apk='/app/DOTHome/DOTHome.apk'
require(changed==[apk],str(changed))
require(dict(a[apk],content=b[apk]['content'])==b[apk],"Metadata changed")
require(xattrs(sys.argv[1],a)==xattrs(sys.argv[2],b),"Extended attributes changed")
print(json.dumps(dict(entries=len(a),changed=changed,mode_owner_group="same",debugfs_ea_list="same",base_image_sha256=sha(sys.argv[1]),image_sha256=sha(sys.argv[2]),apk_sha256=b[apk]["content"]),indent=2))
