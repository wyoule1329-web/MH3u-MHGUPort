from review import *
import xf
from catalog import sections,tables
from seam import measured
from gi4 import src_ids
R=read((base/bpath).read_bytes())[1];Z=read((base/gpath).read_bytes())[1]
T=load()
def skincheck():
 for x in (R,Z):
  keys={(k,t) for k,t,d in x}
  for k,t,d in x:
   if d[:4]!=b'MRL\0':continue
   for i in range(up('<I',d,12)[0]):
    pos=up('<I',d,20)[0]+76*i
    ref=(d[pos+12:pos+76].split(b'\0')[0].decode(),up('<I',d,pos)[0])
    assert ref in keys,ref
 print('PASS Texture links resolve inside both enemy archives.')
 m,im,b=getmm(R)
 assert len(m['mesh_list'])==35 and m['bones']==47 and all(x['material']<len(im) for x in m['mesh_list'])
 assert m['envCount']==sum(x['envelopes']for x in m['mesh_list'])
 print('palettes',[(j,v[0])for j,v in b.items()])
 assert [v[0]for v in b.values()]==[1,4,4,2,6,7]
 assert np.mean(abs(im[1][:,:,:3].astype(float)-im[3][:,:,:3]))>18
 assert np.mean(abs(im[0][:,:,:3].astype(float)-im[4][:,:,:3]))>10
 assert np.mean(im[1][:,:,:3])>np.mean(tex.decode(T[3][2])[:,:,:3])+6
 assert not any(d==T[1][2]for k,t,d in R)
 for name in ['Angry_Start','Angry_Repeat','Angry_End']:
  k=state(b[1][1],name)
  assert np.allclose(k[0,1:4], [1]*3 if name=='Angry_Start' else [.35,.225,.53])
  assert np.allclose(k[-1,1:4], [1]*3 if name=='Angry_End' else [.35,.225,.53])
 print('PASS Old violet albedo absent. Calm texture is the only whole-body map. The three native rage tracks tint the material and restore white.')
 states=xf.parse(R[7][2])['mPartsVisibleGroupList']['mpArray']
 for j in range(3):
  for damaged in [0,1]:
   flags=states[1+j+3*damaged]['mPartsVisibleInfo']['mpArray'];grp=[x['パーツ番号'] for x in flags if x['描画']]
   assert sorted(x['material']for x in m['mesh_list']if x['group']in grp and x['visible'])==([3,4]if damaged else [0,1])
 print('PASS All three part switches route intact and broken surfaces to different pairs of textures.')
def motiontest(rows,small):
 m,im,mat=getmm(rows,small);z=0
 for k,t,d in rows:
  if d[:4]!=b'LMT\0':continue
  b=int(k[-1])
  for i,h in enumerate(clips(d,'<')):
   if not h:continue
   p,n,f,l=up('<4I',d,h);assert p+36*n<=len(d)
   for a in range(p,p+36*n,36):
    j=d[a+3];assert j==255 or m['remap'][j]<m['bones']
    nkey,kptr=up('<2I',d,a+8);assert kptr+nkey<=len(d)
    if nkey:assert sum(unpack(d,a)[0])==f-1
   z+=1
   mesh=world(m,d,i,np.arange(f));assert np.isfinite(mesh).all()
   if small:
    assert i in src_ids[b]
   else:
    s=np.linalg.norm(mesh[:,42:47,:3,0],axis=2);peaks=s.max(0)
    if b==2 and i in (12,28,37):
     assert (s[-1]<.001).all()
     if i==12:
      assert s[90,0]>.8 and s[118,0]<.001 and (s[126,2:]>1).all() and peaks[1]<.001
     else:
      t={28:130,37:114}[i]
      assert s[t-8,1]>.9 and s[t+2,1]<.001 and peaks[0]<.001
    else:assert (peaks<.001).all()
 assert z==(67 if small else 132)
 loops,speeds=measured(rows)
 print('PASS',len(loops),'loop joins. Peak joint turn',max(speeds.values())[0],'degrees per tick.')
 assert max(speeds.values())[0]<50
 assert max(loops.values())[0]<.003
 print('PASS',z,'motion slots, all frames, joint references and loops for',('Giggi' if small else 'Gigginox'))
def fxcheck():
 d=R[402][2]
 for j in [3,12,28,37]:
  o=clips(d,'<')[j];f,_,_,_,p,_=up('<IHBBII',d,o)
  ids=up('<32H',d,p+4);bits=up('<I',d,p)[0]
  assert not {330,331,332}&set(ids)
  n,a=up('<II',d,p+324);frame=0
  for l in range(n):
   mask,t=up('<II',d,a+8*l);assert (mask&~bits)==0
   if j==12:assert mask==bits==0
   elif j==3:
    assert {200,201}.issubset(set(ids))
    if frame==170:assert mask==14016
   elif mask:assert frame>={28:130,37:114}[j]
   frame+=t
  assert frame==f-1
 print('PASS Clutch omits poison effects. Bomb gas at frames 130 and 114. Slot 3 restored to its projectile at 170.')
 for i,t in [(53,114),(54,130)]:
  p=16+32*i
  assert up('<H',R[649][2],p)==(t,)and R[649][2][p+24:p+26]==bytes((25,20))
 for i in (27,56):
  p=16+32*i
  assert R[649][2][p+24:p+26]==bytes((0,19)) and R[649][2][p+16]==0
 print('PASS Poison removed from the two clutch contacts. Bomb hit records line up with gas start frames.')
 assert R[655:669]==T[655:669] and R[16:371]==T[16:371]
 print('PASS Gigginox voice, part records, carves, AI table, travel routes and roster data preserved.')
def questcheck():
 q=read((base/qpath).read_bytes())[1];v=read((src/qpath).read_bytes())[1]
 assert len(q)==len(v)==20 and [j for j in range(20)if q[j]!=v[j]]==[1]
 d=q[1][2];old=v[1][2];species=set();gg=[]
 for i,p in enumerate(up('<14I',d,8),1):
  if not p:continue
  for j in range(up('<H',d,p+8)[0]):
   a=p+10+36*j;id=up('<H',d,a)[0];species.add(id)
   assert d[a+2:a+36]==old[a+2:a+36]
   if id==0x102c:gg.append((i,j))
 assert len(species)==6 and gg==[(5,1),(6,0),(6,1)] and up('<I',q[0][2],12)==(6,)
 print('PASS Three Giggi spawn records in rooms 5 and 6. Six species. Target, spawn coordinates, objectives and rewards preserved.')
 a=(src/namespath).read_bytes();b=(base/namespath).read_bytes()
 assert list(sections(a))[:-1]==list(sections(b))[:-1]
 A=list(tables(a));B=list(tables(b));assert len(A)==len(B)
 for x,y in zip(A,B):
  if x==y:continue
  assert x[:3]==('GMD/monsterName',300,1) and y[:3]==('GMD/monsterName',300,2)
  assert y[-1]==['Gigginox','Giggi']*7
 print('PASS Entry 301 appended in seven languages. All earlier names, recipes and tables preserved.')
if __name__=='__main__':
 skincheck();questcheck();fxcheck();motiontest(R,False);motiontest(Z,True)
