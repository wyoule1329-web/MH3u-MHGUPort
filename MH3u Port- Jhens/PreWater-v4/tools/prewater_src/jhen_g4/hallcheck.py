"""Read back packed assets and run the quest-dependent paths through Unicorn."""
from siegecheck import *
from actor import ROOT,tex
from mod import v,up,read,arc,gs,vs,ext,gmd
from mod import quest as questfile
from catalog import sections,tables
from data import size
from dragon import HARC,JARC,tm,world
from loot import record
from surface import surface,triangles
from ref import sbc,sdl
import numpy as np
def patch(path):return (ROOT/path).read_bytes()
def unpack(path):return read(patch(path))[1]
q=unpack(questfile(11161))
e=patch(ext(11161))
assert len(q)==18 and e==q[17][2] and (up('<I',e,12)[0],e[18],e[20],e[22],e[214])==(11161,14,26,35,249)
assert gmd(q[10][2])[0]=='Festival on the Sea of Sand'
assert 'H. Jhen' in gmd(q[10][2])[4]
for k,t,z in q[9:17]:
 assert z==patch(k.replace(chr(92),'/')+('.qdl' if z==q[9][2]else '.gmd'))
 assert b'11150' not in z and b'11160' not in z and b'm60206'not in z
for r in [2,5,6,7]:assert q[r][0].split(chr(92))[-1].encode() in q[9][2]
host=arc(11150)
assert all(q[i][2]==host[i][2] for i in (0,1,2,3,4,7,8))
print('PASS 11161, original MH3U Festival title, 35 minutes in the Great Desert, G4, seven matched language files, private quest links.')
c=machine()
w(c,fr+4,249);call(c,0x7c34,until=0x7c38)
assert u(c,fr+4)==0 and call(c,0x7bec,until=0x7bf0)==1 and u(c,fr)==246
assert call(c,0x7bec,until=0x7bf0)==0
for name in ('sd','hd'):
 atlas=tex.decode(patch('mhgu_de/micon_'+name+'.tex'));s=72 if name=='sd' else 144
 a=atlas[:s,s:2*s];b=atlas[2*s:3*s,6*s:7*s]
 assert (a[:,:,3]>128).sum()>.25*s*s and (a!=b).sum()>s*s
print('PASS Hallowed board token maps to the logical icon 245, distinct art in both atlases. No stale board override.')
for active,post in [(11161,0),(0,11161),(11160,11161),(11161,11160),(11161,11150),(11150,0),(11160,0)]:
 c=machine();quest(c,active,post);qid=post or active
 for kind in (49,54,55,56,58):
  w(c,fr+8,kind);w(c,fr+12,26)
  call(c,0x10b0,until=0x10b4)
  assert u(c,fr+12)==(43 if kind in (56,58) and qid==11161 else 33)
 if qid in (11160,11161):
  for em in (92,12,0xc5c+256*(qid-11160)):
   w(c,fr,mem);w(c,fr+4,em);w(c,mem+0xa4,mem+0x500);w(c,mem+0x500+44,4)
   assert call(c,0x180820)==1 and c.mem_read(u(c,fr),468)==record(qid==11161)
 path='mhgu_de/dahren_mohran.bin'
 src=patch(path)
 assert list(sections(src))[:-2]==list(sections(v(path)))
 c.mem_write(mem+0x18000,src)
 w(c,base+0x1bde04+4*33,mem+0x18000)
 c.mem_write(base+0xf140,asm(0,'cmp r0,#33;moveq r0,#1;movne r0,#0;bx lr'))
 c.reg_write(UC_ARM_REG_R3,mem+0x13000);c.reg_write(UC_ARM_REG_R2,0)
 ret=call(c,0x1696c0,until=0x1696d0)
 walks=[z for key,z in sections(src) if key=='WALK']
 assert bytes(c.mem_read(ret,u(c,mem+0x13000)))==walks[{11150:0,11160:1,11161:2}[qid]]
print('PASS ARM routes active and posted hunts to the matching WALK section and break rewards. Only 11161 requests the four m43d archives. Map and UI still use m33d.')
extra=sum((len(patch(path))+15)//16*16-(len(v(path))+15)//16*16 for path in ('mhgu_de/dahren_mohran.bin','mhgu_de/tundra.bin'))
assert size+extra<0x1c0000
print('PASS combined mod packages have',0x1c0000-size-extra,'bytes of remaining capacity.')
def piece(walk,ix):
 i,n,o=up('<HHI',walk,4+ix*8);assert i==ix
 return np.frombuffer(walk,'<f',n*9,o).reshape(-1,3,3)
for i,path in enumerate((JARC,HARC),1):
 mon=unpack(path);m=tm.parse(mon[33][2]);t,sk=triangles(m)
 M=world(m)[m['remap'][4]]
 for ix in range(27):
  p=piece(walks[i],ix)
  if ix not in (1,2):
   assert np.array_equal(p,piece(walks[0],ix));continue
  sb=sbc.parse(mon[213+ix][2])
  assert sb['nB']==len(p)==340
  vertices=np.frombuffer(sb['verts'],'<f').reshape(-1,4)[:,:3]
  indices=np.frombuffer(sb['tris'],'<H').reshape(-1,16)[:,6:9]
  assert np.array_equal(vertices[indices],p)
  pp=p@M[:3,:3].T+M[:3,3]
  assert pp[:,:,2].max()<=3800.1
  err=np.array([y-surface(t,x,z)[1]for x,y,z in pp.mean(1)])
  assert abs(err).mean()<16 and np.percentile(err,95)<24 and err.max()<60
 print('PASS',path,'both head states. Contact mesh and collision files agree. 25 other pieces unchanged. Mean absolute rest-pose error at face centers',round(abs(err).mean(),2),'units. 95th percentile signed height error',round(np.percentile(err,95),2))
def items(d,o):return {up('<H',d,p)[0] for p in range(o,len(d)-1,4)}-{0}
sources=[items(q[5][2],24)|items(q[6][2],24),items(mon[68][2],28),items(record(True)[42:130],2)]
found=set.union(*sources)
assert not found.intersection(list(range(3173,3191))+[3292,3293,3295])
assert {3300,3301,3302,3294,3296,3297,3298}<=found
db={k:(i,n,r,p) for k,i,n,r,p in tables(patch('mhgu_de/tundra.bin'))}
def rec(k,j):
 i,n,r,p=db['table'+chr(92)+k]
 assert 0<=j<n
 return p[j*(len(p)//n):(j+1)*(len(p)//n)]
for j in range(5):
 assert items(rec('armorCreateA%02d'%j,1)[10:26],0)<=found
for n,j,slot in [(1,1,63),(1,2,63),(4,1,28)]:
 nn='%02d'%n
 x=rec('weapon'+nn+'BaseData',j);y=rec('weapon'+nn+'LevelData',j)
 num=up('<I',x)[0];r=rec('weaponCreateW'+nn,j)
 assert up('<H',x,4)[0]==slot and x[11]==9
 assert up('<H',r,2)[0]==y[4]==num and items(r[6:22],0)<=found
 assert up('<I',rec('weapon'+nn+'MsgData',j))[0]==num
 assert up('<H',rec('weaponProcessW'+nn,j))[0]==num
print('PASS Hallowed rewards cover every forge ingredient. Two Rarity 10 Sword and Shields and one Rarity 10 Heavy Bowgun have matching creation, model, level and text records.')
for name in ('m33d','a00','a01','a02'):
 path='arc/stage/m33d/'+name+'.arc';basefiles=read(v(path))[1];night=unpack(path.replace('m33d','m43d'))
 assert len(night)==len(basefiles)
 for (k,t,b),(j,s,d) in zip(basefiles,night):
  assert s==t
  if b[:4]==b'TEX\0':
   assert k!=j and b!=d and tex.parse(b)['fmt']==tex.parse(d)['fmt']
   if '_sora'in k or '_skyG'in k:assert tex.decode(d)[:,:,:3].mean()<80
  elif b[:4]==b'MRL\0':
   assert len(b)==len(d) and j==k
   for x in range(up('<I',d,12)[0]):
    off=up('<I',d,20)[0]+x*76+12
    key=d[off:off+64].split(b'\0')[0].decode()
    if any(k0==key for k0,t0,b0 in basefiles if b0[:4]==b'TEX\0'):raise AssertionError(key)
  elif b[:4]==b'SDL\0' and k.endswith('-f'):
   assert b!=d and len(b)==len(d)
   a=sdl.parse(d)
   for e in a['ents']:
    if e['name']=='mLensFlare':assert not any(sdl.values(a,e))
  else:assert (k,b)==(j,d)
print('PASS four night archives, color and lighting overrides. Stage geometry, collision, siege machinery and gameplay scripts retained.')
