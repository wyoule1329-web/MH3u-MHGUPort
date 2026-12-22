from swim import *
from verifyfix import swimtest,work,passboard
import sole,toefit
from pathlib import Path
names=['SandyHunts-V2-1-Core.zip','SandyHunts-V2-2-Sandy-Plains.zip','SandyHunts-V2-3-Rust.zip']
def rustmodel():
 raw=latest(actorfile(55));a=list(arc(raw))
 prev=sole.body(a);new=sole.buildfoot()
 assert prev==rig9.mesh9(73,55)
 p,q=[equip.mod.parse(b) for b in (prev,new)]
 assert p['offsets']==q['offsets']
 ov=p['offsets']['vb'];oi=p['offsets']['ib']
 assert new[:p['offsets']['meshes']+48*f.h(prev,8)]==prev[:p['offsets']['meshes']+48*f.h(prev,8)]
 assert new[oi:]==prev[oi:]
 A,B=[np.frombuffer(r,'u1',oi-ov,ov).reshape(-1,28)for r in (prev,new)]
 assert (A[:,16:]==B[:,16:]).all() and (A[:,6:8]==B[:,6:8]).all()
 for m,n in [(prev,'prev'),(new,'new'),(sole.body(stock(55)),'gu')]:
  v,t,u=toefit.samples(m)
  fmin=[round(float(v[t==tag,1].min()),2) for tag in [17,21]]
  print(n,fmin)
  if n=='prev':assert max(fmin)<-580.
  else:assert min(fmin)>-479. and max(fmin)<-478.
 a=[(n,t,new if b==prev else b)for n,t,b in a]
 blob=pack(a);assert list(arc(blob))==a
 assert sum(i!=j for i,j in zip(a,arc(raw)))==1
 print('Rust original animations, skeleton, indices, binding weights and non-body entries unchanged')
 return {actorfile(55):blob}
def checkdata(files):
 assert len(files)==29
 b=files[f.SUB]
 for j in range(3):
  start,_,size=struct.unpack_from('<III',b,16+16*j);off=0xa0+j*32
  if any(b[off:off+32]):assert b[off:off+32]==sha256(b[start:start+size]).digest()
 for q in [*SANDIDS,11197]:
  path=NX+f'loc/arc/quest/q{q:07}.arc';orig=qq(q);this=list(arc(files[path]))
  assert [(n,t)for n,t,_ in orig]==[(n,t)for n,t,_ in this]
  if q==11197:
   assert this[-1][2][18]==12 and this[1][2]==qq(11276)[2][2]
   assert b'Ioprey' not in files[path]
   for n,t,d in this[8:-1]:
    assert d==files[NX+n+'.gmd'] and b'Ioprey' not in d
    assert any(w.encode()in d for w in ['Wroggi','毒狗龍','毒狗龙'])
   assert this[-1][2]==files[NX+this[-1][0]+'.ext']
   assert [i for i,(v,w)in enumerate(zip(orig[-1][2],this[-1][2]))if v!=w]==[18]
   assert this[5]==orig[5]
  else:
   (n,t,d),=[r for r,u in zip(this,orig)if r!=u]
   assert n.startswith('quest/zako/emSetList/')
   k=f.u(d,32);assert f.h(d,k+8)==3
   assert all(f.h(d,k+10+i*36)==0x1031 and d[k+14+i*36]==7 for i in range(3))
 print('Verified 19 quests, including all other spawn tables, objectives, shared supplies and player rank')
def make():
 b=build(water)
 swimtest(b);work(b);passboard(b)
 groups=[{f.SUB:b,**cv()},spawns(),rustmodel()]
 checkdata({p:b for g in groups for p,b in g.items()})
 for file,group in zip(names,groups):
  p=Path(file);ship.write(p,group);p.chmod(0o644)
if __name__=='__main__':make()
