"""Round-trip the new overlay, check the old selections and run the actual PWL callback."""
from ivory_build import *
import audit,validate_weapons as vw

def tables_test(files):
 class Patched(Current):
  def read(self,k):
   n=k[len(ROOT):]
   return files[n] if n in files else base_file(n)
 db=f.Data(Patched(),gu,CAFE)
 assert db.limits==current().limits and db.pool<0x1c0000
 baseline=dict(f.sections(base_file(BASE)))
 result=dict(f.sections(files[BASE]))
 assert set(result)==set(baseline)|{b'PWLF'}
 assert result[b'PWLF'][:4]==struct.pack('<I',5)
 for tag,a in baseline.items():
  b=result[tag]
  if tag!=b'TBLA':assert a==b
  else:
   assert len(a)==len(b)
   m,=[q for name,q,rows in f.rows(a)if name.endswith('weapon04BaseData')]
   assert {i for i,(v,w)in enumerate(zip(a,b))if v!=w}=={m[10]+m[7]*j+4 for j in (0,1)}
 changed=set();stats=Counter()
 for k in K:
  name=f'weapon{k:02}'
  before=current().existing(name+'BaseData');after=db.existing(name+'BaseData')
  assert len(before)==len(after)
  for typ in [name+'LevelData',name+'MsgData',f'weaponCreateW{k:02}',f'weaponProcessW{k:02}']:
   assert current().existing(typ)==db.existing(typ)
  craft=[f.h(row,2)for row in db.existing(f'weaponCreateW{k:02}')]
  levels={b[4] for b in db.existing(name+'LevelData')}
  ids={f.h(row)for row in db.existing(f'weaponProcessW{k:02}')}
  msgrows=db.existing(name+'MsgData')
  for i,(a,b)in enumerate(zip(before,after)):
   model=f.h(b,4);p=path(k,model)
   stats['records']+=1
   if a!=b:
    assert k==4 and f.h(a,4)==125 and model==69 and a[:4]+a[6:]==b[:4]+b[6:]
    changed.add((k,i))
   if k not in refs()or not refs()[k][2]<=i<sum(refs()[k][2:]):
    assert p not in files,(p,k,i)
    continue
   assert p in files and model==target(k) and model<f.u(weaponlist()[k],4)
   assert f.u(b)==i and f.u(msgrows[i])==i and i in levels and i in ids
   if i==refs()[k][2]:
    assert i in craft,(k,i)
    stats['forges']+=1
   else:
    assert i in craft or i in [slot for lv,slot in struct.iter_unpack('BB',after[i-1][-10:]) if lv],(k,i)
   stats['Ivory stages']+=1
 assert changed=={(4,150),(4,151)}
 assert stats['Ivory stages']==23 and stats['forges']==11
 assert path(4,125)not in files and path(4,69) not in allpaths
 print('Equipment checks',dict(stats), 'remapped', sorted(changed))
 # Confirm the original bad path and resolve both hands every time, with no cached fallback.
 def blades(raw):
  rows=list(arc(raw))
  return {n for n in select(rows,MOD) if n in select(rows,MRL)}
 assert {n.split('/')[-1]for n in blades(base_file(path(11,30)))}=={'sou_l004','sou_r004'}
 for model in (156,30,30,156,30):
  p=path(11,model)
  raw=files[p]if p in files else (gu/f'arc/weapon/w11/{model:03}.arc').read_bytes()
  assert blades(raw)=={f'weapon/w11/sou{model:03}/sou_{hand}{model:03}'for hand in 'lr'}
 print('Resolved paired blade names for a stock GU pair and both Ivory entries')

def visuals(files):
 stats=Counter();matkeys=set()
 for k,(cid,old,i,num) in refs().items():
  m=target(k);p=path(k,m)
  r=list(arc(files[p]))
  assert not audit.problems(r),p
  assert len({(n,t)for n,t,d in r})==len(r)
  intended={folder(k)+f'/{part}{m:03}' for part in parts(k)}
  assert set(select(r,MOD))==set(select(r,MRL))==intended
  images=select(r,TEX)
  for n,texdata in images.items():
   assert tex.reencode_gu_container(texdata)==texdata
   for j in range(tex.parse(texdata)['mips']):
    tex.decode(texdata,j);stats['mip levels']+=1
   stats['textures']+=1
  cf=original(k);expected=select(cf,MOD)
  assert len(intended)==len(expected)
  for n,d in select(r,MOD).items():
   src,=[z for z in expected if z.split('/')[-1][:-3]==n.split('/')[-1][:-3]]
   model=mod.parse(d);be=equip.le(expected[src]);oldm=mod.parse(be)
   check=mod.parse(equip.mod4u2gu.convert(be,edges=True))
   assert len(d)==model['dataEnd']+4
   assert all(check[t]==model[t]for t in ('vb','ib','local','invbind','bone_list','mesh_list'))
   mr=select(r,MRL)[n];spec=vw.maskinfo(mr)
   lib={w[1]:(w,{tag:v for a,v,tag in c},labels)for w,c,labels,_ in mats(select(cf,MRL)[src],True)}
   assert len(spec)==len(model['material_names'])==len(oldm['material_names'])
   for j,mat in enumerate(model['material_names']):
    assert crc(mat) not in matkeys
    matkeys.add(crc(mat))
    cut,th,slots,w=spec[crc(mat)]
    orig,idx,labels=lib[crc(oldm['material_names'][j])]
    assert cut==bool(orig[7]&8)
    if cut:assert th==(orig[7]>>16&255)
    assert w[13]%16==0 and w[13]+w[2]<=len(mr) and w[14]+w[12]<=len(mr)
    rgb=teximg(images[slots[0x371dcdc3]])
    srcimg=cafe_tex(select(cf,TEX)[labels[idx[0xcd06f189]]])
    error=int(np.abs(rgb[:,:,:3].astype(int)-srcimg[:,:,:3]).max())
    assert error<=1
    stats['max RGB error']=max(error,stats['max RGB error'])
    if not cut:assert rgb[:,:,3].min()==255
    assert bool(labels[idx[0xe88e618a]])==bool(slots.get(0x382dcdc3))
    if k==11:assert not cut and not slots.get(0x382dcdc3) and len(spec)==1
    stats['materials']+=1
   stats['components']+=1
 print('Model checks',dict(stats))

def motion_test(files):
 x=s.Sim(files[f.SUB])
 base=s.A+0x140000
 for j,raw in enumerate([base_file(f.TUNDRA),files[BASE]]):
  section,=[b for tag,b in f.sections(raw)if tag==b'PWLF']
  assert len(section)<4096
  x.u.mem_write(base+j*4096,section)
 x.stub(s.M+0xfa08,f'''cmp r0,#0
    movweq r0,#{base&65535}
    movteq r0,#{base>>16}
    bxeq lr
    cmp r0,#1
    movweq r0,#{(base+4096)&65535}
    movteq r0,#{(base+4096)>>16}
    movne r0,#0''')
 res=base+0x2000;buf=base+0x4000
 x.put(s.R+16,res)
 total=0
 for k,b in weaponlist().items():
  n=f.u(b,4);total+=n
  x.u.mem_write(res+8,(f'weapon\\w{k:02}\\pwl\\pl_w{k:02}'.encode()+b'\0').ljust(64,b'\0'))
  x.put(res+0x64,n);x.put(res+0x6c,buf)
  rows=[b'VTBL'+pw(k,i)for i in range(n)]
  x.u.mem_write(buf,b''.join(rows))
  for (nn,i),(old,m) in plan().items():
   if nn!=k:continue
   donor=old if m==SLOTS[k]else f.h(tables().existing(f'weapon{k:02}BaseData')[i],6)
   rows[m]=b'VTBL'+pw(k,donor)
  if k in refs():
   rows[target(k)]=b'VTBL'+pw(k,reference(k))
  for repeat in range(2):
   assert x.call(0x17c04)==0
   actual=bytes(x.u.mem_read(buf,n*20))
   assert actual==b''.join(rows),(k,[(j,actual[j*20:j*20+20].hex(),row.hex()) for j,row in enumerate(rows) if actual[j*20:j*20+20]!=row][:4])
 print('Motion callback checked twice on',total,'slots in',len(weaponlist()),'classes')

def verify_all(files):
 assert set(files)=={path(k,target(k)) for k in refs()}|{BASE,f.SUB}
 assert len(files)==13
 b=files[f.SUB]
 prevexe=base_file(f.SUB)
 assert len(b)==len(prevexe)
 for i in range(3):
  off,_,size=struct.unpack_from('<III',b,16+i*16);h=0xa0+i*32
  if any(b[h:h+32]):assert hashlib.sha256(b[off:off+size]).digest()==b[h:h+32]
 for i,(a,z)in enumerate(zip(prevexe,b)):
  if a!=z:
   assert 0xa0<=i<0x100 or 0x17de14<=i-256<0x17de18 or 0x17de80<=i-256<0x17dec0
 tables_test(files)
 visuals(files)
 motion_test(files)
 stats_test.verify(b);stats_test.hooks(b)
 check_hud.verify(b)
 print('All Ivory overlay tests passed')
