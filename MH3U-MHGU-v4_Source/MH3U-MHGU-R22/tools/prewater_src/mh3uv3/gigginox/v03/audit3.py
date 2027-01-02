"""Independent checks for source selection, motion keys and private effect routing."""
from actor import *
from inspect3 import msgs
from zlib import crc32
from pellet import records
from fx import efl_units
from collections import Counter
from motion import maps
from ref import model
bal=w.cafe(w.em(52))
assert [msgs['Monster'][x]for x in (4,26,52)]==['Gigginox','Giggi','Baleful Gigginox']
rows=read((ROOT/ARC).read_bytes())[1]
assert not any('em052' in k or b'em052' in d for k,t,d in rows)
assert all(pe[i][2]==bal[i][2]for i in [7,8,9,17,18,19]) and all(pe[i][2]!=bal[i][2] for i in [1,4,6])
assert tm.parse(rows[6][2])['vb']==tm.parse(port(pe[6][2],flip=True))['vb']
assert tm.parse(rows[6][2])['vb']!=tm.parse(port(bal[6][2],flip=True))['vb']
for idx,which,desired in [(3,1,skin.body()),(1,4,skin.rage())]:
 out=tex.decode(rows[idx][2])[:,:,:3].astype(float)
 other=tex.decode(gx.gu(bal[which][2],'bc1'))[:,:,:3].astype(float)
 assert abs(out-desired[:,:,:3]).mean()<6 and abs(out-other).mean()>10
def samples(j):
 return {d[128:128+(up('>I',d,36)[0]+1)//2]for k,t,d in w.cafe('arc/sound/se/em/em004/snd_em%03d.arc'%j)if t==0x617b0c47}
normal=samples(4);unique=samples(52)-normal
waves={d[120:120+up('<I',d,8)[0]]for k,t,d in rows[16:59]}
assert not waves&unique and waves<=normal
print('PASS MH3U 004 Gigginox and 026 Giggi identified separately from 052 Baleful. Both skins and body match normal sources. No Baleful-only waves or 052 references.')
print('INFO MH3U shares 3 motion banks, decision table, contact timing and volume files byte-for-byte between these two species.')
d=rows[5][2];o=up('<I',d,24)[0];m=tm.parse(rows[6][2])
assert (crc32(m['material_names'][1].encode())^0xffffffff)==up('<I',d,o+4)[0]
assert (up('<I',d,o+24)[0]>>21)&255==3
p=up('<I',d,o+52)[0];assert up('<2I',d,p+13*12+4)==(4,0xcd06f371)
a=up('<I',d,o+56)[0]
reg={}
for i in range(up('<I',d,a)[0]):
 start=a+up('<I',d,a+4+4*i)[0]
 f,flags,cb,key,tr=up('<5I',d,start);u=a+tr
 assert (flags>>2)==1 and not cb and up('<IB',d,u)==(0xcd06f371,3)
 pairs=[up('<2I',d,u+8+8*j) for j in range(d[u+5])]
 assert pairs[0][0]==0 and pairs[-1][0]==f and all(x[1] in (2,4)for x in pairs)
 reg[key]=pairs
state=4
for name,expected in [('Angry_Start',2),('Angry_Repeat',2),('Angry_End',4)]*2:
 seq=reg[crc32(name.encode())^0xffffffff];assert seq[0][1]==state and seq[-1][1]==expected
 state=expected
print('PASS two normal / rage / calm texture key sequences on the visible m03 material. Live event dispatch requires the game.')
for b,s in [(1,1),(1,2),(1,6),(2,39),(2,40),(2,58),(2,63)]:assert maps[b][s]==17
assert maps[1][4]==25 and maps[2][14]==31
print('PASS seven sustained flight slots use MH3U wingbeats, separate from ceiling and landing poses.')
refs={(k,d[:4])for k,t,d in rows}
efls={k:d for k,t,d in rows if d[:4]==b'EFL\0' and 'em003' in k}
assert len(efls)==16
kinds=Counter()
for k,d in efls.items():
 n,t=up('<HH',d,16)
 assert len(d)==48+up('<I',d,8)[0] and up('<I',d,44)[0]==0
 assert all(48+x+112<=len(d)for x in up('<%dI'%t,d,48+16*n))
 for j in range(n):
  a,b,c,e=up('<4I',d,48+16*j)
  assert (a&255)<t and all(48+(q>>8)<len(d)for q in (a,b,c,e))
 for kind,u,end in efl_units(d):
  kinds[kind]+=1
  def path(o):return d[u+o:end].split(b'\0')[0].decode()
  assert kind in (0,5)
  if kind==0:
   assert (path(112),b'TEX\0')in refs and (path(304),b'EAN\0')in refs
  else:
   assert path(80)==vapour.PATH and (path(80),b'MOD\0')in refs and (path(80),b'MRL\0')in refs
   assert (up('<I',d,u+256)[0]>>12)&1023 in (0,1,2,3)
assert kinds[5]==5
print('PASS 16 private EFLs with',kinds[0],'smoke emitters and 5 brood models. No residual private line, ribbon or lightning-model units.')
mesh=tm.parse(rows[373][2])
for x in mesh['mesh_list']:
 ids=np.array(list(model.strip_triangles(mesh['ib'],x['indexStart'],x['numIndices'])))
 assert ids.size and ids.min()>=x['minV'] and ids.max()<=x['maxV'] and x['maxV']<mesh['vertices']
assert {x['group']for x in mesh['mesh_list']}=={0,1,2,3}
pel={(j,q):(k,r)for j,k,q,b,p,r in records(rows[399][2])}
for q in (330,331,332):
 k,r=pel[(1,q)];assert k==rows[375][0]and up('<I',r,72)[0]==1<<(q-329)
d=rows[402][2]
for s,events in vapour.stages.items():
 p=clips(d,'<')[s];f,_,_,_,addr,_=up('<IHBBII',d,p)
 n,o=up('<2I',d,addr+324);lt=0
 assert f==up('<I',rows[10][2],clips(rows[10][2],'<')[s]+8)[0]
 for a in range(o,o+n*8,8):
  mask,duration=up('<II',d,a)
  assert duration>0
  for i,(start,end,rid)in enumerate(events):
   assert (1,rid)in pel and up('<H',d,addr+4+i*2)[0]==rid and up('<I',d,addr+68+i*4)[0]==4
   assert bool(mask&(1<<i))==(start<=lt<end)
  lt+=duration
 assert lt==f-1
print('PASS clutch and hatch at 73 and 114, poison bomb / burst at 140 and 170, second at 64 and 94. Sequence lengths, masks, textures, models and triangles resolved.')
for i in [417,448,536,547,646]:
 d=rows[i][2]
 for j in range(up('<I',d,8)[0]):
  p=up('<I',d,20+j*8)[0]
  assert up('<f',d,p+12)[0]<=225
  assert max(map(abs,up('<3f4x3f',d,p+16)))<=136
for i,win in reach.windows.items():assert up('<2H',rows[649][2],16+32*i)==win
print('PASS',len(reach.windows),'contact intervals, 5 shell volume tables and projectile bounds. These are data checks, not a live damage simulation.')
