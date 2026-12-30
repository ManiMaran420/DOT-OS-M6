#!/usr/bin/env python3
from dissect.extfs import ExtFS
import hashlib,stat,sys,json
def inv(path):
 d={}
 with open(path,'rb') as f:
  def scan(n,p):
   for t in n.iterdir():
    if t.filename in ('.','..'):continue
    q=p+'/'+t.filename
    if t.filetype==stat.S_IFDIR:scan(t,q)
    elif t.filetype==stat.S_IFREG:
     d[q]=hashlib.sha256(t.open().read()).hexdigest()
    elif t.filetype==stat.S_IFLNK:
     d[q]='symlink:'+hashlib.sha256(t.open().read()).hexdigest()
  scan(ExtFS(f).root,'')
 return d
a,b=map(inv,sys.argv[1:]);removed=sorted(set(a)-set(b));added=sorted(set(b)-set(a));changed=sorted(k for k in set(a)&set(b) if a[k]!=b[k])
assert not changed,changed
assert added==['/app/DOTHome/DOTHome.apk'],added
assert all(x.startswith(tuple('/app/'+p+'/' for p in ['PrintRecommendationService','GoogleJapanese','KoreanInputmethod','PinyinIME'])) for x in removed)
print(json.dumps({'base_entries':len(a),'candidate_entries':len(b),'removed':removed,'added':added,'changed':changed},indent=2))
