from check6 import *
import xfs
def verify(files):
 used=set(json.load(open('sources/3.index.json')))|{n[len(ROOT):]for n in Latest().namelist()+Z.namelist()+patch.namelist()+prior.namelist()}
 assert set(files)&used=={f.SUB,f.IPS,f.TUNDRA,NX+'mhgu_de/micon_sd.tex',NX+'mhgu_de/micon_hd.tex'}
 assert len(files)==79,len(files)
 class Active(Latest):
  def read(self,path):
   n=path[len(ROOT):]
   return files[n]if n in files else live(n)
 d=f.Data(Active(),gu,CAFE);old=tables()
 assert d.pool<POOL and d.limits['HN_MonsterListMsg']==261 and d.limits['itemData']==6568 and d.limits['monsterName']==295
 assert list(f.sections(files[f.TUNDRA]))[:-2]==list(f.sections(live(f.TUNDRA)))
 for key in d.blocks:
  if len(d.blocks[key])==len(old.blocks[key]):continue
  before=old.existing(key);assert d.existing(key)[:len(before)]==before
 for k,b,l in f.labels(list(f.sections(files[f.TUNDRA]))[-1][1]):
  assert all(all(z for z in lang)for lang in l)
  if k=='itemData':assert l[0][::2]==[d.text[0]['Item00'][i]for i in ID3]
  if k=='monsterName':assert l[0]==['Steel Uragaan','Green Nargacuga']
 print('Pool slack',POOL-d.pool,'bytes. Existing rows, all languages and item IDs preserved.')
 seen=set();need=set()
 for q,(m,h,idx,cell)in FAMILIES.items():
  qp=NX+f'loc/arc/quest/q{q:07}.arc';r=list(arc(files[qp]));b=r[-1][2]
  assert len(b)==369 and f.u(b,12)==q and b[18]==(13 if q==STEEL else 12) and b[20]==(5 if q==STEEL else 6)
  assert b[31]==1 and (f.h(b,32),f.h(b,34),f.h(b,100),b[214])==(h,1,h,cell+200)
  assert not any(b[36:46])and not any(b[113:165])and not any(b[204:214])
  assert b[103]==0
  for n,t,b in r[9:]:assert files[NX+n+('.ext'if n.startswith('loc/quest/questData/')else '.qdl'if n.startswith('loc/')else '.gmd')]==b
  for n,t,b in r[5:7]:
   assert sum(b[27:27+b[9]*4:4])==100
   seen.update(f.h(b,i) for i in range(24,24+4*b[9],4))
  donor=f'em{h:03}_00'
  act=list(arc(files[actorfile(h)]));src=mon(donor)
  assert [(n,t)for n,t,b in act]==[(n,t) for n,t,b in src]
  assert all(b==a for (n,t,b),(_,_,a)in zip(act,src) if t in (MOD,MRL)or n.endswith(('_dtbparts','_hitsize','_bodydata'))or n.startswith(('enemy/map','enemy/area')))
  fetch=lambda key:next(d for n,t,d in act if n.endswith(key))
  b=fetch('hagi_s4_'+donor)
  items={f.h(b,i+2)for i in range(26,len(b),4)if b[i]not in(0,255)}
  assert (set(range(SH,GN)) if h==45 else set(range(GN,FN+1)))<=items
  assert not set(SWAPS[h])&items
  print(port.quest(files.__getitem__,q),'carves',sorted(items))
  for state in (0,1):
   pos=(143 if h==45 else 142)+80*state;off=272+96*state
   assert fetch('_dttune')[pos:pos+80]==one(m,'em_status00')[off:off+80]
  if h==45:
   hit=fetch('_attackdata');gas=one('em021_01','em021_00_attackdata')[16+20*32:][:32]
   for k in (15,26,28,42,43,44):
    a=hit[16+k*32:][:32];assert a[12:18]==gas[12:18]and a[24]==gas[24] and a[28]==gas[28]
   assert r[0][2]==quest(11268)[0][2]and r[2][2]==quest(11268)[2][2]and f.h(r[7][2],120)==74
  else:
   assert r[0][2]==next(b for n,t,b in quest(11470) if n.endswith('m06em037_00'))
   assert f.u(r[0][2],12)==6 and fetch('_00_hitdata')[27]==100
   def records(kind):return [o for o in xfs.walk(xfs.parse(fetch('/'+kind+'/em037_00')))if o.get('mMapNo')==6]
   link={o['mKind']:v.arr(o) for o in records('area_link')};clock=fetch('/map_info/em037_00')
   sel={o['mAreaNo']:v.arr(o) for o in records('area_select')}
   areas=set(sel);p=12+6*86
   assert areas=={2,3,5,6,7,8} and v.mask(areas)==f.h(clock,p)
   def route(mask,area,goal,track=()):
    assert area not in track and area in areas
    if area!=goal:
     for dest in migration.candidates(next(t for k,t in link.items() if k&mask),area,goal):
      route(mask,dest,goal,track+(area,))
   for a,opts in sel.items():
    assert min(struct.unpack_from('<3H',clock,p+8+6*a))>0
    for e in opts:
     assert sum(e[f'Next{i}Rand']for i in range(1,5) if e[f'Next{i}Area']!=255)==100
     for i in range(1,5):
      if e[f'Next{i}Rand'] and e[f'Next{i}Area']!=255:route(1,a,e[f'Next{i}Area'])
    route(2,a,8);route(4,a,7)
   print('Deserted Island six native areas, active clocks, feeding, rest and roaming routes.')
 def materials(rec):
  start=len(rec)-32
  for i in range(start,start+16,4):
   n=f.h(rec,i);assert 0<n<3284 and rec[i+2]>0 and rec[i+3]==(2 if i==start else 0)
   need.add(n)
 for p in range(5):
  for j,b in enumerate(d.existing(f'armorCreateA{p:02}')[-2:]):
   materials(b);assert struct.unpack_from('<HH',b)==(1404+j*2,1405+j*2)
 for i,entry in enumerate(d.existing('armorSeriesData')[-4:]):
  assert f.h(entry,11)==535+i and entry[106]==[126,75,100,60][i]
  for sex in 'mf':
   for part in equip.PART:
    p=NX+f'arc/player/com/{sex}/{535+i}/{part}.arc'
    rows=list(arc(files[p]));geo=mod.parse(next(b for n,t,b in rows if t==MOD))
    if part in ('wst','leg'):assert any(x['parent']==255 and x['index']==0 for x in geo['bone_list'])
 for k in (2,4,6,7,9,10,11,12):
  key=f'weapon{k:02}';base=d.existing(key+'BaseData');first=len(old.existing(key+'BaseData'));lv=d.existing(key+'LevelData')
  for row in d.existing(f'weaponCreateW{k:02}')[len(old.existing(f'weaponCreateW{k:02}')):]:
   materials(row);i=f.h(row,2)
   assert first<=i<len(base) and base[i][-10:-8]==bytes([1,i+1])and base[i+1][-10:-8]==bytes(2)
   for idx in [i,i+1]:
    b=base[idx];assert NX+f'arc/weapon/w{k:02}/{f.h(b,4):03}.arc'in files
    v1,=[a for a in lv if a[4]==idx];assert v1[5]==1 and 250<=f.h(v1,6 if k in (4,6,10) else 8)<=350
    proc,=[proc for proc in d.existing(f'weaponProcessW{k:02}')if f.h(proc)==idx]
    if idx>i:need.update(f.h(proc,o)for o in range(4,16,3))
 assert (need&set(range(3276,3284)))==set(range(3276,3284))<=seen
 print('All 40 armor assets, 12 weapon models, 24 craft and upgrade entries. Materials available from rewards.')
if __name__=='__main__':verify(unpack())
