from plains4 import *
from hunts import module
import sim
def test_startup(code):
 count=0
 pre=sim.Sim(core);after=sim.Sim(code)
 for x in [pre,after]:
  x.put(sim.R,sim.REC);x.put(sim.G+0x188ca48,sim.ACT);x.put(sim.ACT+0x48,5)
 for q in [0,11399,11199,*range(11278,11293),11251,11252,11399,0]:
  for x in [pre,after]:x.put(sim.MGR+0xe0,q)
  for a in range(12):
   v=[]
   for x in [pre,after]:
    x.put(sim.REC+0x182,a);x.put(sim.R+4,0);x.call(0x18964)
    v.append(x.get(sim.R+4))
   if q in (0,11399):assert v[0]==v[1]
   else:
    assert v==[int(a==6),int(a in (4,6))],(q,a,v)
   count+=1
 print('Area 4 and 8. Startup masks checked across 18 Sandy Plains quests and controls,',count,'cases.')
if __name__=='__main__':test_startup(module())
def terrain(m):
 sh=list(arc(m[SHARED]));old=items(SHARED)
 assert sh[:len(old)]==old
 rows={(k,t):b for k,t,b in sh}
 assert len(rows)==len(sh)
 ctrls=[b for n,t,b in sh if t==SCHED]
 assert len(ctrls)==7
 for i in BASE:
  s=gs.parse(ctrls[3+i])
  tracks={e['name']:gs.values(s,e)for e in s['ents'] if e['nk']}
  assert tracks['mId']==[i] and tuple(tracks['mBasePos'][0][:3])==BASE[i]
  assert set(tracks['mKowareSeReqArea'])=={4} and tracks['mpModel'][0].replace(chr(92),'/')==key(i)
  assert tracks['mOffset'][-1][1]==-1300 and tracks['PartsDisp']==[1,1,0]
  lib=rows[key(i),MRL]
  for p in range(u(lib,20),u(lib,24),76):
   name=lib[p+12:p+76].split(b'\0')[0].decode().replace(chr(92),'/')
   assert (name,TEX) in rows
  ob=mod.parse(rows[key(i),MOD])
  assert all(group(n)==i for n in ob['material_names'])
  assert ob['meshes']==i+3
 before=items(M40);after=list(arc(m[M40]))
 diff=[(k,d)for (k,t,d),(k0,t0,b)in zip(after,before,strict=True) if d!=b]
 assert len(diff)==3
 tri,g,attrs=sp.geom(4,True)
 bits=attrs[g,3]>>8
 assert set(bits)=={0,1,2,4}
 for n,d in diff:
  if 'kowareObjData' in n:
   assert u(d,4)==7
   assert sorted(struct.iter_unpack('<4BH',d[8:]))==[(4,i,i+3,0,100)for i in BASE]+[(6,j,j-1,0,100) for j in range(1,5)]
   continue
  assert 'a04d-a-w00'in n
  sb=sbc.parse(d)
  tris=np.frombuffer(sb['tris'],'<u2').reshape(-1,16)[:,6:9]
  v=np.frombuffer(sb['verts'],'<f4').reshape(-1,4)[:,:3]
  assert [p['id']for p in sb['parts']]==[0,1,3,5]
  for j,part in enumerate(sb['parts']):
   _,_,start,ntri,idx,nv=part['pairs']
   ns=tris[start:start+ntri]
   assert ns.max()<nv and np.array_equal(v[ns+idx],tri[bits==(1<<(j-1) if j else 0)])
  for mask in range(8):
   total=sum(p['pairs'][3] for p in sb['parts'] if p['id']==0 or not mask&(1<<(p['id']//2)))
   assert total==np.count_nonzero((bits&mask)==0)
 print('Area 4. Three controllers and 15 draws including shadows. All eight combinations matched the MH3U masks on both wall and projectile collision. Ground and other areas unchanged.')
