"""Read back actual archives and serialized records. No game or save required."""
from actor import *
from catalog import tables,sections
from gear import slots,wpbase
from expansion import IPS,limit,notes_sites,entries
from seam import measured
from collections import Counter
from motion import maps
import csv
rows=read((ROOT/ARC).read_bytes())[1]
assert len(rows)==669
assert [j for j in range(669)if rows[j][:2]!=ku[j][:2]]==[371,372,373]
assert all(rows[j][1]==ku[j][1]and rows[j][0].startswith(vapour.PATH)for j in (371,372,373))
assert ARC not in vs and not (ROOT/'arc/enemy/em003_00.arc').exists()
assert set(p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*') if p.is_file())&vs.keys()=={'mhgu_de/micon_sd.tex','mhgu_de/micon_hd.tex','mhgu_de/tundra.bin'}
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
 if f.name!=P(ARC).name:
  models+=1
  for k,t,d in ar:
   if t!=M:continue
   z=tm.parse(d)
   for x in z['mesh_list']:
    assert x['material']<z['materials']
    assert x['streamOff']+(x['vertexStart']+x['numVertices'])*x['stride']<=len(z['vb'])
    assert 2*(x['indexStart']+x['numIndices'])<=len(z['ib'])
assert models==26
print('PASS 27 archives including gear, monster and effects.',textures,'textures and',refs,'material texture references, all resolved locally.')
m=tm.parse(rows[6][2]);assert m['bones']==42
assert [tex.parse(x[2])['fmt'] for x in rows[:5]]==[tex.parse(x[2])['fmt'] for x in ku[:5]]
orig=skin.body();body=tex.decode(rows[3][2])
diff=np.abs(orig[:,:,:3].astype(float)-body[:,:,:3]).mean()
assert orig.shape==body.shape==(1024,1024,4) and diff<6,diff
print('PASS 1024 x 1024 body and native texture formats. Mean absolute RGB conversion error',round(diff,3),'on a scale of 0 to 255.')
states=xf.parse(rows[7][2])['mPartsVisibleGroupList']['mpArray']
groups={z['group'] for z in m['mesh_list']if z['visible'] and z['drawMode']==0xefff}
assert len(states)==7 and rows[655][2][8]==3
for j,start in enumerate((1,6,11)):
 for broken in (0,1):
  flags=states[1+j+3*broken]['mPartsVisibleInfo']['mpArray']
  assert {x['パーツ番号'] for x in flags}==set(range(start,start+4))<=groups
  assert [x['描画'] for x in flags]==([0,0,1,1] if broken else [1,1,0,0])
def joint(b):
 assert b in (65535,255) or m['remap'][b]<42,b
for i in [651,652]:
 d=rows[i][2];n=up('<I',d,8)[0];assert len(d)==16+44*(n+1)
 for o in range(16,16+n*44,44):
  for b in up('<HH',d,o):joint(b)
d=rows[650][2]
for j in range(up('<I',d,8)[0]):
 n,p=up('<2I',d,16+8*j)
 assert p+48*n<=len(d)
 for o in range(p,p+48*n,48):
  for b in up('<HH',d,o):joint(b)
print('PASS collision and camera bone references. Mesh switches for three intact and three broken states.')
ns=0;nc=0;fxcount=0
for i,(k,t,d)in enumerate(rows):
 if d[:4]==b'EFL\0' and d!=ku[i][2]:fxcount+=1
 if d[:4]!=b'HDS\0' and i!=649:continue
 step=32 if i==649 else 56
 assert len(d)==16+step*up('<I',d,8)[0]
 for o in range(16,len(d),step):
  if i==649 and ku[i][2][o+12]!=65:continue
  assert d[o+12:o+18]==bytes([1,0,0,0,2,0]) and d[o+24]==(25 if i==649 else 30)
  if i==649:nc+=1
  else:ns+=1
assert (ns,nc,fxcount)==(19,9,16)
print('PASS poison configuration for',ns,'projectile hits,',nc,'contact hits and',fxcount,'effect files.')
for i,((k,x),(_,y)) in enumerate(zip(lm(rows),lm(ku),strict=True)):
 for j,(h,g) in enumerate(zip(clips(x,'<'),clips(y,'<'),strict=True)):
  assert bool(h)==bool(g)
  if not h:continue
  p,n,f,l=up('<4I',x,h)
  assert (f,l)==up('<2I',y,g+8) and p+n*36<=len(x)
  assert sum(x[t+3]!=255 for t in range(p,p+36*n,36))==61
  for t in range(p,p+36*n,36):joint(x[t+3])
loops,speeds=measured(rows)
assert len(loops)==39 and len(speeds)==132 and max(loops.values())[0]<.001
assert max(speeds.values())[0]<50
print('PASS all 132 motion slots across 6 banks, 39 loop seams, no missing host slot or length mismatch.')
def stage3(d):
 return [m for m in xf.walk(xf.parse(d)) if m.get('mMapNo')==3]
adj=travel.adj
patrol=stage3(travel.refs()['enemy/area_patrol/_map03'])
choices=stage3(rows[662][2]);assert sorted(z['mAreaNo'] for z in choices)==list(adj)
for z in choices:
 a=z['mAreaNo']
 assert a in [m['mAreaNo'] for m in patrol if m['mIndex']==0]
 assert min(up('<3H',rows[661][2],12+3*86+8+6*a))>0
 assert all(a in adj[b] for b in adj[a])
 for entry in z['mAreaSelDataArray']['mpArray']:
  destinations={entry[f'Next{i}Area']:entry[f'Next{i}Rand'] for i in range(1,5) if entry[f'Next{i}Area']!=255}
  assert set(destinations)==set(adj[a])-{entry['BackArea']} and min(destinations.values())>0 and sum(destinations.values())==100
for m in stage3(rows[659][2]):
 graph=m['mAreaSelDataArray']['mpArray']
 for a in adj:
  for dst in ([5] if m['mKind']==4 else adj):
   i=a
   for _ in range(5):
    if i==dst:break
    options=[j for j in adj if graph[i][f'A{j:02}']==1]
    assert options and set(options)<=set(adj[i])
    i=min(options,key=lambda z:graph[z][f'A{dst:02}'])
   assert i==dst
print('PASS Tundra areas 2 through 6, all 20 ordered routes,',sum(map(len,adj.values())),'directed gates, sleep paths, patrol records and timers.')
questrows=read((ROOT/quest(11162)).read_bytes())[1]
assert len(questrows)==20 and up('<I',questrows[0][2],12)[0]==6
for i,(k,t,d) in enumerate(questrows):
 if i>=11:
  suffix='qdl' if i==11 else 'ext' if i==19 else 'gmd'
  assert (ROOT/(k.replace(chr(92),'/')+'.'+suffix)).read_bytes()==d
 if i<10:assert k.split(chr(92))[-1].encode()in questrows[11][2]
 if i in [4,8]:
  rolls=list(it('<HBB',d[24:24+4*d[9]]))
  assert sum(r for _,_,r in rolls)==100 and all(3304<=x<3310 and n>0 for x,n,_ in rolls)
  if i==4:assert {x for x,n,r in rolls}==set(range(3304,3310))
head=questrows[-1][2]
assert (up('<I',head,12)[0],head[18],head[214],up('<I',head,57)[0])==(11162,12,250,12600)
assert all(up('<H',head,j)[0]==3 for j in (32,42,100))
assert gmd(questrows[12][2])[4]=='Hunt a Gigginox'
def rolltable(d,o):
 total=0
 while d[o]!=255:
  w,n,i=up('<BBH',d,o);assert w*n>0 and 3304<=i<=3309
  total+=w;o+=4
 assert total==100
 return o+4
for k,t,d in rows[664:]:
 for start in (26,26+d[14]*4):rolltable(d,start)
reward=P('Patch/exefs/subsdk1').read_bytes()[256+0x17bde0:256+0x17bde0+468]
assert reward==drops.record()
off=42
for j in range(4):off=rolltable(reward,off)
print('PASS quest links, seven language entries, G2 header, area 6 spawn, main and subquest pools, five carve and shiny tables, capture and three part reward pools.')
key='mhgu_de/tundra.bin';out=(ROOT/key).read_bytes()
assert list(sections(out))[:-2]==list(sections(v(key)))
lst=list(tables(out))[len(list(tables(v(key)))):]
allrows={k:(i,n,d)for k,i,n,h,d in lst}
assert len(allrows)==len(lst)
def tab(k):return allrows['table\\'+k]
def msg(k):return allrows['GMD/'+k]
assert msg('monsterName')[:2]==(300,1) and msg('monsterName')[2]==['Gigginox']*7 and msg('HN_MonsterListMsg')[:2]==(266,1)
assert tab('itemData')[:2]==(3304,7) and msg('itemData')[:2]==(6608,14)
names=msg('itemData')[2][:14:2];materials=set()
def recipe(row,o):
 r=list(it('<HBB',row[o:o+16]))
 assert len(set(x for x,_,_ in r))==4 and up('<HH',row,o+20)==(3310,2)
 assert all(3304<=x<=3309 and qty and flag==(2 if i==0 else 0) for i,(x,qty,flag)in enumerate(r))
 materials.update(x for x,_,_ in r)
 return ', '.join(str(qty)+' x '+names[x-3304] for x,qty,_ in r)
recipes=[];armor=msg('armorSeriesData')[2]
assert tab('armorSeriesData')[:2]==(1416,2) and msg('armorSeriesData')[:2]==(14160,20)
for j in range(5):
 i,n,d=tab(f'armorCreateA{j:02}')
 assert n==1 and up('<HH',d)==(1416,1417)
 recipes.append([armor[j]+' / '+armor[10+j],recipe(d,10)])
for n,slot in slots.items():
 b=f'weapon{n:02}'
 i,num,d=tab(b+'BaseData')
 assert num==1 and up('<IH',d)==(i,slot)
 assert (ROOT/f'arc/weapon/w{n:02}/{slot:03}.arc').is_file()
 assert tab(b+'LevelData')[2][4:6]==bytes([i,1])
 assert msg(b+'MsgData')[:2]==(6*i,6)
 r=tab(f'weaponCreateW{n:02}')[2]
 assert up('<HHH',r)==(1,i,0)
 recipes.append([msg(b+'MsgData')[2][0],recipe(r,6)])
assert materials==set(range(3304,3310))
with open('Recipes.csv','w',encoding='utf-8-sig',newline='')as f:
 wr=csv.writer(f);wr.writerow(['Equipment','Required materials']);wr.writerows(recipes)
print('PASS original Tundra sections preserved, new monster strings, 6 materials used, 1 scrap, 10 armor and 6 weapon recipes.')
def ips(f):return {pc:buf for pc,p,buf in entries(f.read_bytes())}
old=ips(P('base')/IPS);new=ips(P('Patch/exefs')/IPS)
assert old.keys()==new.keys() and all(new[k]==old[k]for k in old.keys()-limit.keys()-notes_sites)
for pc in limit:assert up('<I',new[pc])[0]&4095==limit[pc]+19
for pc in notes_sites:assert new[pc][0]==169-(pc==0x55ff3c)
print('PASS item and Monster List upper bounds. Every unrelated IPS entry unchanged.')
