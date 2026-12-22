from preview_models import *
import audit,validate_weapons
def verify(files):
 class Patched(validate_weapons.Installed):
  def read(self,k):
   n=k[len(ROOT):]
   return files[n]if n in files else live(n)
 db=f.Data(Patched(),gu,CAFE)
 assert db.limits==tables().limits and db.pool<0x1c0000
 for (tag,a),(tag2,b) in zip(f.sections(snapshot(f.TUNDRA)),f.sections(files[f.TUNDRA])):
  assert tag==tag2
  if tag!=b'TBLA':assert a==b
  else:
   assert len(a)==len(b)
   allowed=set()
   for name,meta,rows in f.rows(a):
    m=re.search(r'weapon(\d\d)BaseData$',name)
    if m:
     for j in range(len(rows)):
      if (int(m[1]),j+meta[8])in plan():allowed.add(meta[10]+meta[7]*j+4)
   assert {i for i,(v,w)in enumerate(zip(a,b))if v!=w}==allowed
 stats=Counter()
 changed=set();custom=set()
 for k in K:
  name=f'weapon{k:02}'
  before=tables().existing(name+'BaseData');after=db.existing(name+'BaseData')
  assert len(before)==len(after)
  for typ in [name+'LevelData',name+'MsgData',f'weaponCreateW{k:02}',f'weaponProcessW{k:02}']:
   assert tables().existing(typ)==db.existing(typ)
  craft=[f.h(row,2)for row in db.existing(f'weaponCreateW{k:02}')]
  levels={b[4] for b in db.existing(name+'LevelData')}
  ids={f.h(row) for row in db.existing(f'weaponProcessW{k:02}')}
  msgrows=db.existing(name+'MsgData')
  for i,(a,b) in enumerate(zip(before,after)):
   model=f.h(b,4);p=path(k,model)
   stats['weapon records']+=1
   if a!=b:
    assert plan()[k,i]==(f.h(a,4),model) and a[:4]+a[6:]==b[:4]+b[6:]
    assert f.u(b)==i and f.u(msgrows[i])==i and i in levels and i in ids
    assert p in files and p not in allpaths
    assert (i in craft)or (i-1 in craft and after[i-1][-10:-8]==bytes([1,i]))
    changed.add((k,i))
   else:assert p not in files
   if not model or strings().get((k,i))=='DUMMY':continue
   assert p in allpaths or p in files,(i,p,strings().get((k,i)))
   assert model<f.u(weaponlist()[k],4)
   if p in files or p in {p for _,p in weapons_cached()}:
    custom.add((k,i))
    assert f.u(b)==i and f.u(msgrows[i])==i and i in levels and i in ids
    assert p in files or p in cat['files']
  # Walk every forge selection, including all branches and both levels
  # of the 38 MH3U weapon lines.
  for i in craft:
   if not i:continue
   b=after[i];model=f.h(b,4)
   if (k,i)in custom:
    stats['custom forge selections']+=1
    assert f.u(b)==i and model and path(k,model)in (set(files)|set(cat['files']))
    for lv,other in struct.iter_unpack('BB',b[-10:]):
     if lv:assert other==i+1 and f.h(after[other],4)==model
 assert len(custom)==72 and stats['custom forge selections']==38
 assert changed==set(plan())
 print('Equipment records checked',dict(stats),'custom stages',len(custom),'changes',len(changed))
 allmod=[p for p in set(cat['files'])|set(files) if '/arc/weapon/'in p]
 for p in allmod:
  r=list(arc(files[p]if p in files else live(p)))
  assert not audit.problems(r),p
  if p not in files:continue
  assert len({(n,t)for n,t,d in r})==len(r)
  k=int(p[-10:-8]);m=int(p[-7:-4])
  for n,texdata in select(r,TEX).items():
   assert tex.reencode_gu_container(texdata)==texdata
   for i in range(tex.parse(texdata)['mips']):tex.decode(texdata,i)
   stats['textures']+=1
  if m!=SLOTS[k]:
   old,=[a for (j,a),v in MOVED.items() if j==k and v==m]
   orig=list(arc(live(path(k,old))))
   for (on,ot,od),(n,t,d)in zip(orig,r):
    assert on.replace(f'{old:03}',f'{m:03}')==n and ot==t
    if t in (TEX,MOD):assert od==d
    if t==MRL:
     assert d[f.u(d,24):]==od[f.u(od,24):]
   continue
  cf=getrows(k)
  expected=select(cf,MOD)
  assert len(expected)==len(select(r,MOD))
  for n,d in select(r,MOD).items():
   assert n.endswith(f'{m:03}')and f'/w{k:02}/'in n and n.split('/')[-2].endswith(f'{m:03}')
   src,=[z for z in expected if z.split('/')[-1][:-3]==n.split('/')[-1][:-3]]
   model=mod.parse(d);be=equip.le(expected[src]);oldm=mod.parse(be)
   check=mod.parse(equip.mod4u2gu.convert(be,edges=True))
   assert len(d)==model['dataEnd']+4
   assert all(check[t]==model[t]for t in ('vb','ib','local','invbind','bone_list','mesh_list'))
   mr=select(r,MRL)[n];spec=validate_weapons.maskinfo(mr)
   lib={w[1]:(w,{tag:v for a,v,tag in c},labels)for w,c,labels,_ in mats(select(cf,MRL)[src],True)}
   for j,mat in enumerate(model['material_names']):
    cut,th,slots,w=spec[crc(mat)]
    orig,idx,labels=lib[crc(oldm['material_names'][j])]
    assert cut==bool(orig[7]&8)
    if cut:assert th==(orig[7]>>16&255)
    assert w[13]%16==0 and w[13]+w[2]<=len(mr) and w[14]+w[12]<=len(mr)
    rgb=teximg(select(r,TEX)[slots[0x371dcdc3]])
    srcimg=cafe_tex(select(cf,TEX)[labels[idx[0xcd06f189]]])
    assert np.abs(rgb[:,:,:3].astype(int)-srcimg[:,:,:3]).max()<=1
    if not cut:assert rgb[:,:,3].min()==255
    if '_add' in mat:assert w[14] and w[12]==144
   stats['Lucent components']+=1
 print(len(allmod),'weapon archives including the six unreferenced old slots. Verified new textures',stats['textures'],'Lucent models',stats['Lucent components'])
@lru_cache(None)
def weapons_cached():return list(weapons())
if __name__=='__main__':verify(assets())
