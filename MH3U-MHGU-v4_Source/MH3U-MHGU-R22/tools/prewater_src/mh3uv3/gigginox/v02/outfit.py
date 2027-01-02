from basegear import *
import regear
from gearinfo import pwl
def repackage(cafe,native,out,old,new):
 player=native.startswith("arc/player/")
 raw=w.cafe(cafe);orig=read(v(native))[1]
 base=next(d for k,t,d in raw if t==T and k.endswith('_BM') and 'common' not in k)
 bm=nxtex(base)
 rgba=tex.decode(bm).copy();rgba[:,:,:3]=rgba[:,:,3:4];rgba[:,:,3]=255;mask=tex.encode_gu(rgba,"bc3")
 mods=[d for k,t,d in raw if t==M]
 assert len(mods)==sum(t==M for _,t,_ in orig)
 # Private NX archive and material keys. Material hashes remain from the same native template.
 result=[];changes={}
 for k,t,d in orig:
  if 'common' not in k:
   name=k.replace(old,new)
   assert name!=k,(k,old,new)
   changes[k]=name
 for k,t,d in orig:
  if player and t==regear.CTC:continue
  if player and t==regear.XFS:d=regear.face_visible(d)
  if t==M:
   src=mods.pop(0)
   rep=regear.convert_player(src,d) if player else port(src,True,True)
   d=bind(rep,d)
  if t==T and k in changes and (k.split('\\')[-1].endswith(old+'_BM') or k.endswith('_BM+A')):d=mask if k.endswith('_BM+A') else bm
  if d[:4]==b'MRL\0':
   for a,b in sorted(changes.items(),key=lambda x:-len(x[0])):
    d=d.replace(a.encode()+b'\0',b.encode()+b'\0')
  result.append((changes.get(k,k),t,d))
 assert any(t==T and d==bm for k,t,d in result)
 for k,t,d in result:
  if d[:3]!=b'MRL':continue
  for j in range(up('<I',d,12)[0]):
   ref=up('64s',d,up('<I',d,20)[0]+76*j+12)[0].split(b'\0')[0].decode()
   assert any(key==ref and typ==T for key,typ,_ in result) or 'common' in ref,(k,ref)
 assert out not in vs
 savearc(out,result)
def buildgear():
 for g in 'mf':
  for i in range(2):
   for part in ('helm','body','arm','wst','leg'):
    old=str(342+i%2);new=str(563+i)
    k=f'arc/player/com/{g}/{old}/{part}.arc'
    repackage(armor(g,(94+i),part),k,k.replace(old,new),old,new)
 print('20 armor archives')
 for n,i,slot in [(1,36,64),(3,41,57),(6,23,37),(7,34,50),(11,39,61),(12,5,29)]:
  old={1:"059",3:"009",6:"013",7:"014",11:"004",12:"015"}[n];new=f'{slot:03}'
  k=f'arc/weapon/w{n:02}/{old}.arc'
  assert pwl[n][12+16*slot]==0 and pwl[n][12+16*int(old)]==0
  repackage(wp(n,i),k,k.replace(old,new),old,new)
  print(k.replace(old,new))
if __name__=='__main__':buildgear()
