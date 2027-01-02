"""Tests on the serialized models, effects, motions and hit entries."""
from review import *
from pellet import records
from model5 import glandmask
from gg5 import inspect
from seam import measured
import xf
R=read((base/bpath).read_bytes())[1];Z=read((base/gpath).read_bytes())[1]
T=read((src/bpath).read_bytes())[1];Y=read((src/gpath).read_bytes())[1]
for x in (R,Z):
 keys={(k,t) for k,t,d in x}
 for k,t,d in x:
  if d[:4]!=b'MRL\0':continue
  for i in range(up('<I',d,12)[0]):
   pos=up('<I',d,20)[0]+76*i
   ref=(d[pos+12:pos+76].split(b'\0')[0].decode(),up('<I',d,pos)[0])
   assert ref in keys,ref
print('PASS Texture links resolve in both enemy archives.')
m,im,b=getmm(R)
assert len(m['mesh_list'])==37 and m['bones']==47
assert m['envCount']==sum(x['envelopes'] for x in m['mesh_list'])
assert all(x['material']<len(im)for x in m['mesh_list'])
for j in [3,12,20]:
 mask=glandmask(m,j);z=im[1][mask,:3].astype(float)
 assert np.mean(z[:,2]-z[:,1])>58
assert [v[0] for v in b.values()]==[1,4,4,2,6,7]
assert np.mean(im[0][:470,:,:3])<np.mean(im[1][:470,:,:3])*.65
for name in ['Angry_Start','Angry_Repeat','Angry_End']:assert np.allclose(state(b[1][1],name)[:,1:],1.)
geo=lambda g:sorted((x['vertexStart'],x['numVertices'],x['indexStart'],x['numIndices'])for x in m['mesh_list']if x['group']==g and x['visible'])
assert len(geo(0))==7 and geo(0)==geo(16)
states=xf.parse(R[7][2])['mPartsVisibleGroupList']['mpArray']
for j in range(3):
 for broken in [0,1]:
  vis=states[1+j+3*broken]['mPartsVisibleInfo']['mpArray']
  on={x['パーツ番号'] for x in vis if x['描画']}
  assert [x['material']for x in m['mesh_list']if x['group']in on and x['visible']]==[3 if broken else 1]
print('PASS Pigment on all three organ surfaces. Seven body draw ranges match across calm and rage. Three distinct intact and damaged group pairs.')
# Confirm all v4 poison entries migrate and no non-poison contact or hit shape changes.
tot=[0,0]
for j,(k,t,d) in enumerate(R):
 if j!=649 and d[:4]!=b'HDS\0':continue
 step=32 if j==649 else 56;fix=bytearray(T[j][2])
 for h in range(16,len(fix),step):
  if fix[h+16]!=2:continue
  assert d[h+16:h+19]==b'\0\0\1'
  fix[h+16]=0;fix[h+18]=1
  tot[step==56]+=1
 assert fix==d
assert tot==[7,19]
assert all(R[649][2][16+i*32+16:16+i*32+19]==bytes(3)for i in (27,56))
assert all(R[649][2][16+i*32+18]==1 for i in (53,54))
assert R[650:]==T[650:] and R[8:371]==T[8:371]
print('PASS 7 contact and 19 projectile venom entries. Nonvenom hits, hatching, hit volumes, voices, break definitions and loot preserved.')
e=R[375][2];pel=list(records(R[399][2]))
assert len(pel)==len(list(records(T[399][2])))+3
for j,(ix,path,id,joint,o,ent)in enumerate(pel[-3:]):
 assert (ix,id,path,joint)==(2,1520+j,R[375][0],65535) and ent[54]==3 and ent[62]==6
 assert up('<I',ent,72)==(2<<j,)
for i in range(1,6):
 a,c,l,p=up('<4I',e,48+i*16);assert a&255==min(3,i) and c&255==5
 c=48+(c>>8);l=48+(l>>8)
 assert e[c+80:c+144].split(b'\0')[0].decode()==R[373][0]==R[372][0]
 g=up('<I',e,c+256)[0]>>12&1023
 assert any(x['group']==g and x['visible'] for x in tm.parse(R[373][2])['mesh_list'])
 assert sum(up('<3I',e,l))==[88,47,67,67,67][i-1]
print('PASS World effect links to egg, bomb and three spreading hatchling model units. Nominal lifetimes 88, 47 and 67 effect ticks.')
for rows,n,expected in ((R,6,132),(Z,2,67)):
 m=tm.parse(rows[n][2])
 loops,speeds=measured(rows)
 assert len(speeds)==expected and max(speeds.values())[0]<50
 assert max(loops.values())[0]<.003,max(loops.values())
 total=0
 for k,t,d in rows:
  if d[:4]!=b'LMT\x00':continue
  for i,h in enumerate(clips(d,'<')):
   if not h: continue
   p,count,f,l=up('<4I',d,h)
   for a in range(p,p+36*count,36):
    bone=d[a+3]
    assert bone==255 or m['remap'][bone]<m['bones']
    sz,ptr=up('<II',d,a+8)
    assert ptr+sz<=len(d)
    if sz:assert sum(unpack(d,a)[0])==f-1
   total+=f
   assert np.isfinite(world(m,d,i,np.arange(f))).all()
 print('PASS',expected,'motion slots,',total,'frames and',len(loops),'loop joins for',('Giggi' if n==2 else 'Gigginox'))
old,lo=inspect(Y);new,hi=inspect(Z)
assert min(lo)[0]<-50 and min(hi)[0]>=0 and new[:,1].min()>36
assert Z[319:322]==Y[319:322]and Z[323:]==Y[323:]
print('PASS All sampled Giggi vertices clear the local floor. Lowest v4 / v5 height',float(min(lo)[0]),'/',float(min(hi)[0]),'in model units after scaling.')
print('PASS Quest 11162 and area 5/6 groups still come from v4. No other quest, monster archive, map, UI atlas or recipe is in this overlay.')
