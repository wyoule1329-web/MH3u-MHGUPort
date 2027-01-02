from common import *
from fans import module,feathers
from beam import beam
from rock import steel,refs
from test import test
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

def save(name,d):
 path=P/name
 with ZipFile(path,'w')as z:
  for k,v in d.items():
   zi=ZipInfo(ROOT+k);zi.external_attr=0o100644<<16
   z.writestr(zi,v,compress_type=ZIP_DEFLATED,compresslevel=6)
 with ZipFile(path)as z:
  assert z.namelist()==[ROOT+k for k in d]
  assert all(z.read(ROOT+k)==v for k,v in d.items())
 print(name,path.stat().st_size)

def verify(k,b):
 old=actor(k);new=list(arc(b));names={(n,t):v for n,t,v in new}
 assert len(new)==len(names)
 changes=[n for n,t,d in old if names[n,t]!=d]
 extra=len(new)-len(old)
 assert (len(changes),extra)=={MON:(1,5),ICE:(6,3),STEEL:(3,3)}[k],(changes,extra)
 assert all(names[n,t]==d for n,t,d in old if n.startswith('shell/em/')and '_00_shell' in n)
 paths={n for n,t,v in new}
 for n,t,v in new:
  if t==DEF and n.startswith('shell/'):assert set(refs(v))<=paths
  if n.endswith(('em049_01_002_s','em049_01_012','em049_01_013','em049_810')) and v[:3]==b'EFL':
   assert set(refs(v))<=paths,(n,set(refs(v))-paths)
 if k==ICE:
  assert any(i==4044 and p.endswith('em049_810')for i,p,a in pel(one(new,'pel/em/em049_01u'))[2])
  assert any(i==0 and p.endswith('em049_01_002_s')for i,p,a in pel(one(new,'pel/em/em049_01b'))[2])
 if k==MON:
  hd=one(new,'em037_02_00_hitdata')
  assert hd[32]==2 and hd[40]==35
 print(k,len(changes),'modified,',extra,'added. Stock shell data unchanged.')

def main():
 assert __debug__
 new={CORE:module(),MON:feathers(),ICE:beam(),STEEL:steel()}
 old={k:last(k)for k in new}
 assert len(new)==4 and all(v!=old[k]for k,v in new.items())
 assert len(old[CORE])==len(new[CORE])
 test(new[CORE])
 for k in [MON,ICE,STEEL]:verify(k,new[k])
 save('Frost-and-Quills.zip',new)
 split={'1-Lucent-Nargacuga.zip':[CORE,MON],'2-Glacial-Agnaktor.zip':[ICE],'3-Steel-Uragaan.zip':[STEEL]}
 assert sorted(k for ks in split.values()for k in ks)==sorted(new)
 for name,ks in split.items():save(name,{k:new[k]for k in ks})
 save('Restore-Pillars-and-Quills.zip',old)
 m={ROOT+k:{label:hashlib.sha256(d[k]).hexdigest() for label,d in [('before',old),('after',new)]}for k in new}
 (P/'manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
