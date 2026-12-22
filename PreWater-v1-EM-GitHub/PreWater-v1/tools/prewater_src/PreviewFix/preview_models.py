"""Keep weapon IDs stable. Give the Eclipse family distinct models and put the
six out-of-bounds models back into unused slots in GU's player weapon lists."""
from weapon_sources import *
from live import live
import weapon_materials as wm
import functools
SLOTS={0:117,1:132,3:110,4:70,6:61,7:72,8:65,9:168,10:98,11:101,12:94}
MOVED={(4,147):71,(4,148):72,(6,151):62,(6,152):72,(6,153):71,(12,158):93}
def path(k,m):return NX+f'arc/weapon/w{k:02}/{m:03}.arc'
@functools.lru_cache(None)
def plan():
 changes={}
 for k,ids,old,labels in lucents():
  for i in ids:changes[k,i]=old,SLOTS[k]
 for (k,old),new in MOVED.items():
  first,second=[i for i,b in enumerate(tables().existing(f'weapon{k:02}BaseData')) if f.h(b,4)==old]
  for i in (first,second):changes[k,i]=old,new
 assert len(changes)==30
 return changes

def retarget(k,old,new):
 # Retain every internal material hash. Only the model path and texture
 # resource paths are relocated. The old external archive can remain unused.
 rows=list(arc(live(path(k,old))))
 def move(s):return s.replace(f'{old:03}',f'{new:03}')
 def adjust(d):
  out=bytearray(d)
  for j in range(f.u(d,12)):
   off=f.u(d,20)+76*j+12
   src=f.cstr(d,off)
   assert move(src)!=src
   out[off:off+len(src)]=move(src).encode()
  return bytes(out)
 return pack([(move(n),t,adjust(b) if t==MRL else b)for n,t,b in rows])

def additive(srcname):
 # Match the two additive glow layers to the equivalent GU switch axe
 # programs. Preserve the donor's two independent animation tracks.
 lib,=select(native_w(8,16),MRL).values()
 name='XfB__m00_axe016_add_01_' if 'add00' in srcname else 'XfB__m20_axe016_add_02_'
 (w,cmds,labels,block),=[r for r in mats(lib)if r[0][1]==crc(name)]
 assert w[0]==0x23823d1b and w[14] and w[12]==144
 anim=lib[w[14]:w[14]+144];assert len(anim)==144
 return w,cmds,bytearray(block),anim

def eclipse(k,host,target):
 src=getrows(k);models=select(src,MOD);materials=select(src,MRL);textures=select(src,TEX)
 old=select(native_w(k,host),MOD)
 def label(s):return s.split('/')[-1][:-3]
 def relocate(n):return n.replace(f'{host:03}',f'{target:03}')
 assert {label(n)for n in old}=={label(n)for n in models}
 # The GU paths are class specific. Keep each secondary component in the
 # same archive, including bow arrows, scabbards, paired blades and shields.
 directory=relocate(next(iter(old)).rsplit('/',1)[0])
 base=directory+'/'+directory.split('/')[-1]
 images={};parts=[]
 for dest in old:
  n,=[x for x in models if label(x)==label(dest)]
  srcraw=equip.le(models[n])
  md=bytearray(equip.mod4u2gu.convert(srcraw,edges=True))
  m=mod.parse(md)
  assert m['material_names']==mod.parse(srcraw)['material_names']
  records=[];animations=[];keys={}
  def use(slot,mode):
   suffix={'mask':'_cut_BM','solid':'_BM','gloss':'_BM+A','sphere':'_'+slot.split('/')[-1]}[mode]
   key=base+suffix
   if key not in images:images[key]=wm.image(textures[slot],mode)
   return keys.setdefault(key,len(keys)+1)
  lookup={w[1]:(w,{tag:v for a,v,tag in commands},labels)for w,commands,labels,_ in mats(materials[n],True)}
  for j,name in enumerate(m['material_names']):
   w0,slots,labels=lookup[crc(name)]
   newname=name+f'p{k:02}_{target:03}_'+label(dest)
   pos=m['offsets']['materials']+128*j
   assert len(newname)<128
   md[pos:pos+128]=newname.encode().ljust(128,b'\0')
   diffuse=labels[slots[0xcd06f189]]
   sphere=labels[slots.get(0xe88e618a,0)]
   mask=bool(w0[7]&8)
   assert mask==name.startswith('XfBA')
   if '_add' in name:
    assert k==8
    w,cmds,block,anim=additive(name)
    animations.append((w,anim))
   else:
    kind=('metal_cut'if mask else 'metal') if sphere else ('cut' if mask else 'glow' if '_emi_'in name else 'plain')
    w,cmds,block=wm.donor(kind)
   w[1]=crc(newname)
   if mask:w[7]=(w[7]&~0xff00)|((w0[7]>>16&255)<<8)
   main=use(diffuse,'mask' if mask else 'solid')
   for i,(a,v,tag)in enumerate(cmds):
    if a&15!=3:continue
    if a==0x371dcdc3:idx=main
    elif a==0x382dcdc3:idx=use(sphere,'sphere')
    else:
     assert a==0x385dcdc3
     idx=main if mask and not sphere else use(diffuse,'gloss')
    struct.pack_into('<I',block,12*i+4,idx)
   records.append((w,block))
  end=len(wm.genlib(records,keys))
  for w,anim in animations:w[14]=end;end+=len(anim)
  lib=wm.genlib(records,keys)+b''.join(a for _,a in animations)
  assert len(lib)==end
  parts.extend([(relocate(dest),MRL,lib),(relocate(dest),MOD,bytes(md))])
 return pack([(n,TEX,b)for n,b in images.items()]+parts)

def database():
 # Target one field in each affected TBLA row. PWLF is DE's native
 # conditional motion-set override, only for the new slots.
 chunks=[];changed=set();pwlf=[]
 for tag,b in f.sections(snapshot(f.TUNDRA)):
  assert tag!=b'PWLF'
  if tag==b'TBLA':
   out=bytearray(b)
   for name,meta,rows in f.rows(b):
    match=re.search(r'weapon(\d\d)BaseData$',name)
    if not match:continue
    k=int(match[1])
    for j,row in enumerate(rows):
     ident=meta[8]+j
     assert f.u(row)==ident
     if (k,ident) not in plan():continue
     old,new=plan()[k,ident]
     assert f.h(row,4)==old and (k,ident)not in changed
     changed.add((k,ident))
     struct.pack_into('<H',out,meta[10]+j*meta[7]+4,new)
   b=bytes(out)
  chunks.append((tag,b))
 assert changed==set(plan())
 targets={}
 for (k,i),(old,new)in plan().items():
  donor=old if new==SLOTS[k] else f.h(tables().existing(f'weapon{k:02}BaseData')[i],6)
  assert targets.setdefault((k,new),donor)==donor
 assert len(targets)==17
 for (k,new),donor in sorted(targets.items()):
  assert new in avail(k)[0] and path(k,new) not in allpaths
  old=pw(k,new);ref=pw(k,donor)
  assert (old[4:12]==ref[4:12] or (k,new)==(12,93)) and (old[12:]==ref[12:] or k==9)
  if f.u(old)!=f.u(ref):
   assert NX+f'arc/weapon/w{k:02}/g{f.u(ref):02}.arc' in allpaths
   pwlf.append((k,new,f.u(old),f.u(ref)))
 data=bytearray(4+8*len(pwlf));struct.pack_into('<I',data,0,len(pwlf))
 for j,(k,m,before,after)in enumerate(pwlf):
  struct.pack_into('<IHBB',data,4+8*j,len(data),m,before,after)
  data.extend(f'pl_w{k:02}'.encode()+bytes(2))
 chunks.append((b'PWLF',bytes(data)))
 base=snapshot(f.TUNDRA)
 out=bytearray(base[:32])+bytearray(12*len(chunks))
 struct.pack_into('<H',out,6,len(chunks))
 for i,(tag,v)in enumerate(chunks):
  struct.pack_into('<4sII',out,32+12*i,tag,len(out),len(v));out.extend(v)
 assert tables().pool+len(out)-len(base)+16<0x1c0000
 print('Motion overrides',pwlf)
 return bytes(out)
def assets():
 out={f.TUNDRA:database()}
 for (k,old),new in MOVED.items():out[path(k,new)]=retarget(k,old,new)
 for k,ids,host,titles in lucents():out[path(k,SLOTS[k])]=eclipse(k,host,SLOTS[k])
 return out
if __name__=='__main__':
 a=assets()
 print(len(a),sum(len(v)for v in a.values()))
