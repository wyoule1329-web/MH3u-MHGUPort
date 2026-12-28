"""Offline readback of the built files. Keep all tests independent of forge inputs."""
from paths4 import *
from mod import gs,vs,arc,quest,gmd,it
from catalog import sections,tables
from expansion import IPS,limit,notes_sites,entries
from boss import newboss,clips,FX
from pellet import records
from ref import tools_mod as tm,tools_tex as tex
from skins import target_blocks,cafe_mips
import csv, numpy as np, gx
M=0x58a15856;T=0x241f5deb
ROOT=base/'romfs/nativeNX'
rows=read((base/newboss).read_bytes())[1]
assert len(rows)==672
files=set(f.relative_to(base) for f in base.rglob('*') if f.is_file())
changed={str(f) for f in files if (src/f).is_file()}
assert len(files)==40 and changed=={ns,'exefs/'+IPS,namespath,*['romfs/nativeNX/mhgu_de/micon_'+v+'.tex' for v in ('hd','sd')]}
for f in files:
 if str(f) not in changed:
  z=f.relative_to('romfs/nativeNX').as_posix()
  assert z not in vs and z not in gs,z
print('PASS 35 additions and 5 shared files. No existing quest, monster archive or equipment archive replaced.')
refs=0; models=0; textures=0
for f in ROOT.rglob('*.arc'):
 if '/quest/' in str(f):continue
 ar=read(f.read_bytes())[1]
 texs={k:d for k,t,d in ar if t==T}
 for k,t,d in ar:
  if d[:4]!=b'MRL\0':continue
  for i in range(up('<I',d,12)[0]):
   key=up('64s',d,up('<I',d,20)[0]+76*i+12)[0].split(b'\0')[0].decode()
   assert key in texs and texs[key][:4]==b'TEX\0',(f,k,key)
   refs+=1
 for k,d in texs.items():
  desc=tex.parse(d)
  assert min(desc[z] for z in ('width','height','mips'))>=1 and len(desc['data'])>0
  textures+=1
 if f.name!=Path(newboss).name:
  models+=1
  for k,t,d in ar:
   if t!=M:continue
   z=tm.parse(d)
   for x in z['mesh_list']:
    assert x['material']<z['materials']
    assert x['streamOff']+(x['vertexStart']+x['numVertices'])*x['stride']<=len(z['vb'])
    assert 2*(x['indexStart']+x['numIndices'])<=len(z['ib'])
assert models==24
print('PASS 25 archives including weapons, both armor models and the monster.',textures,'textures and',refs,'local texture references resolved.')
source=gx.cafe(gx.em(52))
for j,i in [(3,1),(0,4)]:
 for mip,((z,_),o) in enumerate(zip(target_blocks(rows[j][2]),cafe_mips(source[i][2]),strict=True)):
  assert np.all(z[:,:,:2]==255) and not np.any(z[:,:,2:8])
  diff=(z[:,:,8:]!=o)
  if mip<3:
   y,x,s=816>>(mip+2),736>>(mip+2),96>>(mip+2)
   diff[y:y+s,x:x+s]=False
  assert not diff.any()
print('PASS MH3U em052 normal and enraged color blocks match on all 11 levels outside the independent charged sac patch. Both skins are opaque.')
pel={q:(k,p,r)for j,k,q,b,p,r in records(rows[400][2]) if j==1}
for i in (340,341):
 k,p,r=pel[i]
 assert k==FX and up('<I',r,72)[0]==i-339 and up('<3f',r)==(6,84,-651)
K=read(Path('base/khezu.arc').read_bytes())[1]
for i in range(401,407):
 old=K[i-1][2]
 native=set()
 for h in clips(old):
  if h:
   p=up('<I',old,h+8)[0]
   if p:native.update(up('<32H',old,p+4))
 d=rows[i][2]
 for h in clips(d):
  if not h:continue
  p=up('<I',d,h+8)[0]
  if p:assert (set(up('<32H',d,p+4))-{0})<=native|pel.keys()
hde=rows[650][2]
assert up('<I',hde,8)==(67,) and not any(hde[i+18]==1 for i in range(16,len(hde)-32,32))
for bank,slot,tick,hit in [(2,12,160,65),(2,28,160,54),(2,37,144,53),(4,1,144,65)]:
 d=rows[401+bank][2];h=clips(d)[slot];p=up('<I',d,h+8)[0]
 assert up('<IHH',d,p)==(3,340,341)
 n,q=up('<II',d,p+324)
 assert n==4 and up('<6I',d,q)==(0,tick,3,6,1,24)
 d=rows[8+bank][2];p,N,fr=up('<III',d,clips(d)[slot])
 assert fr==275
 track={d[t+3]:d[t] for t in range(p,p+36*N,36)}
 assert all(track[a]==(4 if 154<=a<=157 else 1)for a in range(150,170))
 z=hde[16+32*hit:48+32*hit]
 assert up('<HH',z)==(tick if hit!=65 else 0,30) and (z[12],z[18],z[25])==(65,0,20)
print('PASS 4 charged sac actions, ticks 144 or 160, 30-tick effects and electric hit windows. No animated hatchling tracks or unresolved new effect links.')
allowed={3311,3312,3313,3314,465,3307,3309}
drops=set()
questrows=read((ROOT/quest(11163)).read_bytes())[1]
assert questrows[1][2]==arc(11159)[1][2]
assert len(questrows)==20 and up('<I',questrows[0][2],12)[0]==6
for i,(k,t,d) in enumerate(questrows):
 if i>=11:
  suffix='qdl' if i==11 else 'ext' if i==19 else 'gmd'
  assert (ROOT/(k.replace(chr(92),'/')+'.'+suffix)).read_bytes()==d
 if i<10:assert k.split(chr(92))[-1].encode()in questrows[11][2]
 if i in [4,8]:
  rolls=list(it('<HBB',d[24:24+4*d[9]]))
  assert sum(r for _,_,r in rolls)==100 and all(x in allowed and n>0 for x,n,_ in rolls)
  if i==4:assert {x for x,n,r in rolls}==allowed
  drops.update(i for i,n,w in rolls)
head=questrows[-1][2]
assert (up('<I',head,12)[0],head[18],head[214],up('<I',head,57)[0])==(11163,12,251,12600)
assert all(up('<H',head,j)[0]==3 for j in (32,42,100))
assert gmd(questrows[12][2])[4]=='Hunt a Baleful Gigginox'
def rolltable(d,o):
 total=0
 while d[o]!=255:
  w,n,i=up('<BBH',d,o);assert w*n>0 and i in allowed
  drops.add(i)
  total+=w;o+=4
 assert total==100
 return o+4
for k,t,d in rows[665:670]:
 for start in (26,26+d[14]*4):rolltable(d,start)
reward=(base/ns).read_bytes()[256+0x173000:256+0x173000+468]
off=42
for j in range(4):off=rolltable(reward,off)
assert drops==allowed
print('PASS G2 Tundra, area 6, quest links and 7 languages. Main and subquest rolls, 5 carve and shiny pairs, capture and 3 part reward pools total 100% each.')
old=(src/namespath).read_bytes();new=(base/namespath).read_bytes()
assert list(sections(old))[:-2]==list(sections(new))[:-2]
before=list(tables(old));after=list(tables(new))
for (a,x,c,_,d),(b,y,n,_,z) in zip(before,after,strict=True):
 assert (a,x)==(b,y) and n>=c
 if isinstance(d,bytes):assert z.startswith(d) and len(z)*c==len(d)*n
 else:
  for l in range(7):assert d[l*c:l*c+c]==z[l*n:l*n+c]
t={a:(x,c,d)for a,x,c,_,d in after}
def get(k,j=-1):
 i,n,d=t['table\\'+k]
 w=len(d)//n;j%=n
 return d[j*w:j*w+w]
def msg(k):
 i,n,d=t['GMD/'+k]
 return d[:n]
assert msg('monsterName')==['Gigginox','Giggi','Baleful Gigginox'],msg('monsterName')
assert t['GMD/HN_MonsterListMsg'][:2]==(266,2)
names=dict(enumerate(msg('itemData')[::2],3304));names[465]='Lightning Sac'
for j in range(5):
 assert up('<I',get('itemData',j+7))[0]==3311+j
assert names[3315]=='B.Giggi Scrap+'
gear=[];used=set()
def recipe(row,o):
 r=list(it('<HBB',row[o:o+16]))
 assert len(set(x for x,_,_ in r))==4 and up('<HH',row,o+20)==(3315,2)
 assert all(x in drops and qty and flag==(2 if i==0 else 0)for i,(x,qty,flag)in enumerate(r))
 used.update(x for x,_,_ in r)
 return [f'{qty} × {names[x]}'for x,qty,_ in r]
armor=msg('armorSeriesData')
for i in range(2):
 d=get('armorSeriesData',i+2)
 assert up('<IH',d)==(1418+i,1418+i) and up('<H',d,11)==(565+i,)
 assert d[103:]==get('armorSeriesData',i)[103:]
 for j in range(5):
  row=get(f'armorCreateA{j:02}')
  assert len(row)==42 and up('<HH',row)==(1418,1419)
  gear.append([armor[20+10*i+j],['Blademaster','Gunner'][i],9000,*recipe(row,10),'2 × '+names[3315]])
for j in range(6):
 d=get('armorProcessA00',j+6)
 assert up('<HH',d)==(1418,1419) and d[8]==j+2 and up('<H',d,13)[0] in drops
for n,slot,k in [(6,38,'Light Bowgun'),(7,52,'Long Sword'),(11,62,'Dual Blades'),(12,31,'Hunting Horn')]:
 b=f'weapon{n:02}';a=get(b+'BaseData');lvl=get(b+'LevelData')
 x,c,_=t['table\\'+b+'BaseData'];no=x+c-1
 assert up('<IH',a)==(no,slot)
 assert (ROOT/f'arc/weapon/w{n:02}/{slot:03}.arc').is_file()
 assert lvl[4:6]==bytes([no,1]) and up('<H',lvl,6 if n==6 else 8)[0] in (275,285,265,280)
 assert n==6 or a[17]==3 and up('<H',lvl,12)[0] in (34,26,36)
 assert t['GMD/'+b+'MsgData'][:2]==((no-1)*6,12)
 row=get(f'weaponCreateW{n:02}')
 assert up('<HHH',row)==(1,no,0)
 gear.append([msg(b+'MsgData')[6],k,up('<I',a,12)[0],*recipe(row,6),'2 × '+names[3315]])
assert used==drops and len(gear)==14
with open('Recipes.csv','w',encoding='utf-8-sig',newline='')as f:
 writer=csv.writer(f);writer.writerow(['Equipment','Class','Zenny','Key material','Material 2','Material 3','Material 4','Scrap']);writer.writerows(gear)
print('PASS preserved every v20 row and localized string. Verified 10 Gigginox Z pieces, 6 upgrades per piece, 4 direct forge weapons, all 7 recipe materials obtainable, 2 scraps per craft.')
def ips(f):return {pc:buf for pc,p,buf in entries(f.read_bytes())}
old=ips(src/'exefs'/IPS);new=ips(base/'exefs'/IPS)
assert old.keys()==new.keys() and all(new[k]==old[k]for k in old.keys()-limit.keys()-notes_sites)
for pc in limit:assert up('<I',new[pc])[0]&4095==limit[pc]+24
for pc in notes_sites:assert new[pc][0]==170
print('PASS item and Monster List upper bounds. Every unrelated IPS entry unchanged.')
