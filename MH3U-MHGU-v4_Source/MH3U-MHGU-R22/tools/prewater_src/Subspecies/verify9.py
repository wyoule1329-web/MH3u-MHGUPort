from package9 import *
import test9
from unicorn.arm_const import UC_ARM_REG_R4,UC_ARM_REG_R5
def verify(files):
 used=known()
 allowed={f.SUB,f.IPS,f.TUNDRA,NX+'mhgu_de/micon_sd.tex',NX+'mhgu_de/micon_hd.tex',WFILE,BFILE,NX+'mhgu_de/great_baggi.bin'}
 assert len(files)==91
 assert set(n for n in set(files)&used if not ('11156'in n or '11277'in n))==allowed
 for path in files:
  if '11156'in path or path==BFILE or path.endswith('great_baggi.bin'):assert files[path]==base(path)
  if path.endswith('11277.ext'):assert [i for i,(a,b)in enumerate(zip(files[path],base(path)))if a!=b]==[18] and files[path][18]==11
 assert base(BFILE)==read(BFILE[len(NX):])
 wrows={(n,t):b for n,t,b in arc(files[WFILE])}
 assert all(wrows.get((n,t))==b for n,t,b in arc(files[BFILE]))
 assert all((c,t)in {(hashpath(n),v) for n,v in wrows} for fid,c,t in wrog9()[1])
 for key,b in files.items():
  if not key.endswith('.arc'):continue
  rows=list(arc(b));lookup={(n,t)for n,t,b in rows}
  if key not in (BFILE,WFILE,*[actorfile(i)for i in (55,42)]) and '/player/'not in key and '/weapon/'not in key:continue
  for n,t,d in rows:
   if t==MRL:
    for path in re.findall(rb'(?:enemy|player|weapon)\\[^\0]+',d):
     path=path.decode().replace(chr(92),'/')
     if '/common/'not in path:assert (path,TEX)in lookup,(n,path)
   if t==MOD and n.startswith(('player/','weapon/','enemy/')):
    p=equip.mod.parse(d)
    assert p['dataEnd']+4==len(d) and all(i['material']<len(p['material_names']) for i in p['mesh_list'])
 print('All mod archives read. Tundra hunt, Great Baggi file and DE data identical to base.')
 class Active(Old):
  def read(self,path):
   n=path[len(ROOT):]
   return files[n]if n in files else base(n)
 d=f.Data(Active(),gu,CAFE);old=data()
 assert d.pool<POOL and d.limits['HN_MonsterListMsg']==263 and d.limits['itemData']==6584 and d.limits['monsterName']==297
 assert list(f.sections(files[f.TUNDRA]))[:-2]==list(f.sections(base(f.TUNDRA)))
 for key in d.blocks:
  if len(d.blocks[key])==len(old.blocks[key]):continue
  before=old.existing(key);assert d.existing(key)[:len(before)]==before
 for k,b,l in f.labels(list(f.sections(files[f.TUNDRA]))[-1][1]):
  assert all(all(z for z in lang)for lang in l)
  if k=='itemData':assert l[0][::2]==[d.text[0]['Item00'][i]for i in ID3]
  if k=='monsterName':assert l[0]==['Rust Duramboros','Sand Barioth']
 print('Pool slack',POOL-d.pool,'bytes. Existing rows, all languages and item IDs preserved.')
 seen=set();need=set()
 x=test7x=__import__('test7').equipped(files[f.SUB])
 for q,(m,h,idx,cell)in NEW.items():
  qp=NX+f'loc/arc/quest/q{q:07}.arc';r=list(arc(files[qp]));b=r[-1][2]
  assert len(b)==369 and f.u(b,12)==q and b[18]==(14 if q==RUST else 13) and b[20]==5
  assert b[31]==1 and (f.h(b,32),f.h(b,34),f.h(b,100),b[214])==(h,1,h,cell+200)
  assert not any(b[36:46])and not any(b[113:165])and not any(b[204:214])
  assert b[103]==0
  for n,t,b in r[9:]:assert files[NX+n+('.ext'if n.startswith('loc/quest/questData/')else '.qdl'if n.startswith('loc/')else '.gmd')]==b
  for n,t,b in r[5:7]:
   assert sum(b[27:27+b[9]*4:4])==100
   seen.update(f.h(b,i) for i in range(24,24+4*b[9],4))
  donor=f'em{h:03}_00'
  act=list(arc(files[actorfile(h)]));src=stock(h)
  assert all(b==a for (n,t,b),(_,_,a)in zip(act,src) if n.endswith(('_dtbparts','_hitsize','_bodydata'))or n.startswith('shell/'))
  fetch=lambda key:next(d for n,t,d in act if n.endswith(key))
  b=fetch('hagi_s4_'+donor)
  items={f.h(b,i+2)for i in range(26,len(b),4)if b[i]not in(0,255)}
  assert not set(SWAPS[h])&items
  print(port.quest(files.__getitem__,q),'carves',sorted(items))
  assert f.u(r[0][2],12) in hr.links(m)
  for n,t,bb in act:
   if t==DEF and '_12_'in n:
    assert len(inspectdef(bb)[1])==KIND[h,int(n[-2:])]
    for ref in re.findall(rb'shell\\[^\0]+',bb):
     assert ref.decode().replace(chr(92),'/') in [n for n,t,d in act]
   if t==0x7cd0e77e:
    groups={g['パーツ番号']for g in xfs.walk(xfs.parse(bb))if 'パーツ番号'in g}
    mesh=next(b for n,t,b in act if n.endswith('/'+donor) and t==MOD)
    assert groups<={g['group']for g in equip.mod.parse(mesh)['mesh_list']}
  def records(kind):return [o for o in xfs.walk(xfs.parse(fetch('/'+kind+'/'+donor)))if o.get('mMapNo')==5]
  link={o['mKind']:v.arr(o) for o in records('area_link')};clock=fetch('/map_info/'+donor)
  sel={o['mAreaNo']:v.arr(o) for o in records('area_select')}
  areas=set(sel);p=hr.INFO
  assert areas=={6,7,8,10} and hr.mask(areas)==f.h(clock,p)
  assert {o['mAreaNo']for o in records('area_patrol')}==areas
  assert len(records('area_eat'))==1 and f.h(clock,p+2)==1<<hr.roster.MEAL[m] and f.h(clock,p+4)==1<<10
  def route(mask,area,goal,track=()):
   assert area not in track and area in areas
   if area!=goal:
    for dest in migration.candidates(next(t for k,t in link.items() if k&mask),area,goal):
     assert dest in hr.links(m)[area]
     route(mask,dest,goal,track+(area,))
  for a,opts in sel.items():
   assert min(struct.unpack_from('<3H',clock,p+8+6*a))>0
   for e in opts:
    assert sum(e[f'Next{i}Rand']for i in range(1,5) if e[f'Next{i}Area']!=255)==100
    for i in range(1,5):
     if e[f'Next{i}Rand'] and e[f'Next{i}Area']!=255:route(1,a,e[f'Next{i}Area'])
   route(2,a,hr.roster.MEAL[m]);route(4,a,10)
   pp=stage()[f'stage/_point_pos/map05/m05a{a:02}']
   for dest in hr.links(m)[a]:assert {pp[i+12]&3 for i in range(12,len(pp),32)if pp[i+26]==dest}>={1,2}
   x.put(s.MGR+0xe0,q);x.put(s.ACT+0xb5f0,h);x.put(s.ACT+0x1053,5+a*256);x.put(s.ACT+0x73f0,1)
   for dest in range(11):
    x.put(s.ACT+0x73f8,dest)
    x.u.reg_write(UC_ARM_REG_R4,s.ACT);x.u.reg_write(UC_ARM_REG_R5,0)
    result=x.call(0x17b200)
    assert result==(s.M+0x250480+32*(q-RUST) if dest in hr.links(m)[a] else 0),(q,a,dest,hex(result))
  print('Roaming, feeding, sleep, areas, active timers and exit tests passed',h)
 def materials(rec):
  start=len(rec)-32
  for i in range(start,start+16,4):
   n=f.h(rec,i);assert 0<n<3292 and rec[i+2]>0 and rec[i+3]==(2 if i==start else 0)
   need.add(n)
 for p in range(5):
  for j,b in enumerate(d.existing(f'armorCreateA{p:02}')[-2:]):
   materials(b);assert struct.unpack_from('<HH',b)==(1408+j*2,1409+j*2)
 for i,entry in enumerate(d.existing('armorSeriesData')[-4:]):
  assert f.h(entry,11)==555+i and entry[106]==[126,75,116,69][i]
  for sex in 'mf':
   for part in equip.PART:
    p=NX+f'arc/player/com/{sex}/{555+i}/{part}.arc'
    rows=list(arc(files[p]));geo=mod.parse(next(b for n,t,b in rows if t==MOD))
    if part in ('wst','leg'):assert any(x['parent']==255 and x['index']==0 for x in geo['bone_list'])
 for k in (0,2,3,6,7,8,10):
  key=f'weapon{k:02}';bases=d.existing(key+'BaseData');first=len(old.existing(key+'BaseData'));lv=d.existing(key+'LevelData')
  for row in d.existing(f'weaponCreateW{k:02}')[len(old.existing(f'weaponCreateW{k:02}')):]:
   materials(row);i=f.h(row,2)
   assert first<=i<len(bases) and bases[i][-10:-8]==bytes([1,i+1])and bases[i+1][-10:-8]==bytes(2)
   for idx in [i,i+1]:
    b=bases[idx];assert NX+f'arc/weapon/w{k:02}/{f.h(b,4):03}.arc'in files
    v1,=[a for a in lv if a[4]==idx];assert v1[5]==1 and 250<=f.h(v1,6 if k in (4,6,10) else 8)<=350
    proc,=[proc for proc in d.existing(f'weaponProcessW{k:02}')if f.h(proc)==idx]
    if idx>i:need.update(f.h(proc,o)for o in range(4,16,3))
 assert (need&set(range(3284,3292)))==set(range(3284,3292))<=seen
 print('All 40 armor assets, 9 weapon models, 18 craft and upgrade entries. Materials available from rewards.')
if __name__=='__main__':
 fs=unpack9()
 verify(fs);test9.check9(fs[f.SUB],fs[f.IPS])
