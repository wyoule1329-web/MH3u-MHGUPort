"""Build the Ivory weapon overlay from the released NoSwim smithy update."""
from ivory_inputs import *
import weapon_materials as wm
import records
HBG=69
PREFIX={0:'two',1:'one',2:'ham',3:'lan',4:'hbg',6:'lbg',7:'swo',8:'axe',9:'gun',10:'bow',11:'sou'}
PARTS={1:['one','sld'],3:['lan','sld'],7:['ken','saya'],9:['gun','sld'],10:['bow','ya'],11:['sou_l','sou_r']}
def target(k):
 return HBG if k==4 else refs()[k][1]
def folder(k):
 return f'weapon/w{k:02}/{PREFIX[k]}{target(k):03}'
def parts(k):
 return PARTS.get(k,[PREFIX[k]])
def build_model(k):
 cid=refs()[k][0];model=target(k)
 rows=original(k);models=select(rows,MOD);materials=select(rows,MRL);textures=select(rows,TEX)
 assert {n.rsplit('/',1)[1] for n in models}=={p+f'{cid:03}'for p in parts(k)}
 root=folder(k)
 stem=root+'/'+root.split('/')[-1]
 images={};art=[];cache={}
 for part in parts(k):
  # GU composes both names from the requested model number, including
  # sou_lNNN and sou_rNNN. Do not inherit donor archive filenames.
  dest=f'{root}/{part}{model:03}'
  src,=[n for n in models if n.endswith(f'/{part}{cid:03}')]
  mesh=equip.le(models[src])
  converted=bytearray(equip.mod4u2gu.convert(mesh,edges=True))
  m=mod.parse(converted)
  assert m['material_names']==mod.parse(mesh)['material_names']
  names_by_crc={w[1]:(w,{tag:v for _,v,tag in cmds},labels)for w,cmds,labels,block in mats(materials[src],True)}
  idx={};specs=[]
  def bind(ref,kind):
   suffix={'mask':'_cut_BM','solid':'_BM','gloss':'_BM+A','sphere':'_'+ref.split('/')[-1]}[kind]
   key=stem+suffix
   assert cache.setdefault(key,(ref,kind))==(ref,kind)
   if key not in images:images[key]=wm.image(textures[ref],kind)
   return idx.setdefault(key,len(idx)+1)
  for j,label in enumerate(m['material_names']):
   orig,cmd,paths=names_by_crc[crc(label)]
   assert orig[0]==0x5fb0ebe4
   cut=bool(orig[7]&8)
   assert cut==label.startswith('XfBA')
   base=paths[cmd[0xcd06f189]];env=paths[cmd[0xe88e618a]]
   assert base.endswith('_BM')and '/common/'not in base
   if env:kind='metal_cut' if cut else 'metal'
   elif cut:kind='cut'
   elif '_emi_' in label:kind='glow'
   else:kind='plain'
   # Each draw has its own material. Only coverage masks use the image
   # alpha for visibility. Solid surfaces route gloss to a separate BC4 map.
   w,commands,block=wm.donor(kind)
   key=label+f'il{k:02}_{model:03}_{part}'
   assert len(key)<128
   a=m['offsets']['materials']+128*j
   converted[a:a+128]=key.encode().ljust(128,b'\0')
   w[1]=crc(key)
   if cut:w[7]=(w[7]&~0xff00)|((orig[7]>>16&255)<<8)
   main=bind(base,'mask' if cut else 'solid')
   for ci,(cmd0,value,tag) in enumerate(commands):
    if cmd0&15!=3:continue
    if cmd0==0x371dcdc3:t=main
    elif cmd0==0x382dcdc3:t=bind(env,'sphere')
    else:
     assert cmd0==0x385dcdc3
     t=main if kind=='cut' else bind(base,'gloss')
    struct.pack_into('<I',block,ci*12+4,t)
   specs.append((w,block))
  art.extend([(dest,MRL,wm.genlib(specs,idx)),(dest,MOD,bytes(converted))])
 return pack([(name,TEX,buf)for name,buf in images.items()]+art)

def reference(k):
 # GU Lagia series used for the corresponding sound and motion profiles.
 cid,old,i,count=refs()[k]
 bases=current().existing(f'weapon{k:02}BaseData')
 sound,={f.h(row,6)for row in bases[i:i+count]}
 assert any(f.h(b,4)==sound for b in bases[:i])
 return sound
def profiles():
 for k in refs():
  before=pw(k,target(k));after=pw(k,reference(k))
  assert before[4:8]==after[4:8]
  if before!=after:
   assert f.u(before)!=f.u(after)
   assert NX+f'arc/weapon/w{k:02}/g{f.u(after):02}.arc' in allpaths
   yield k,target(k),f.u(before),f.u(after)
def datafile():
 assert HBG in avail(4)[0] and path(4,HBG)not in prev()
 assert all(f.h(b,4)!=HBG for b in current().existing('weapon04BaseData'))
 raw=base_file(BASE)
 sections=[]
 edits=0
 for tag,payload in f.sections(raw):
  if tag==b'TBLA':
   d=bytearray(payload)
   for name,r,rows in f.rows(payload):
    if not name.endswith('weapon04BaseData'):continue
    assert r[8]==150 and len(rows)==2
    for j,row in enumerate(rows):
     assert f.h(row,4)==125
     struct.pack_into('<H',d,r[10]+j*r[7]+4,HBG)
     edits+=1
   payload=bytes(d)
  assert tag!=b'PWLF'
  sections.append((tag,payload))
 assert edits==2
 p=list(profiles())
 assert p==[(0,25,0,1),(1,8,1,0),(2,7,1,0),(4,69,0,4),(9,17,0,16)]
 data=bytearray(4+8*len(p));struct.pack_into('<I',data,0,len(p))
 for j,(k,m,old,new) in enumerate(p):
  struct.pack_into('<IHBB',data,4+j*8,len(data),m,old,new)
  data.extend(f'pl_w{k:02}'.encode()+bytes(2))
 sections.append((b'PWLF',data))
 out=bytearray(raw[:32])+bytearray(len(sections)*12)
 struct.pack_into('<H',out,6,len(sections))
 for j,(tag,payload)in enumerate(sections):
  struct.pack_into('<4sII',out,32+12*j,tag,len(out),len(payload));out.extend(payload)
 assert current().pool+len(out)-len(raw)+16<0x1c0000
 return bytes(out)

def runtime_fix():
 # The existing conditional motion handler already checked the table path,
 # slot bounds and current value. Match exact count / motion / slot before
 # copying the remaining carry parameters of the two Lagia models.
 raw=base_file(f.SUB)
 assert raw==records.build()
 assert pw(4,125)==struct.pack('<4I',4,0,2,0)
 assert pw(9,101)==struct.pack('<4I',16,0,0,0x1807)
 old=records.PWL_FIX+0x14
 extra=0x17de80
 out=bytearray(raw)
 def write(at,code,prev=None):
  b=asm(at,code);a=256+at
  assert out[a:a+len(b)]==(asm(at,prev)if prev else bytes(len(b)))
  out[a:a+len(b)]=b
  return at+len(b)
 write(old,f'b {extra}','cmp r2,#93')
 assert write(extra,f'''
    cmp r2,#{HBG}
    cmpeq lr,#4
    cmpeq r4,#147
    addeq r4,r0,r1
    moveq r7,#2
    streq r7,[r4,#8]
    beq 0x17de4c
    cmp r2,#17
    cmpeq lr,#16
    cmpeq r4,#174
    addeq r4,r0,r1
    movweq r7,#0x1807
    streq r7,[r4,#12]
    beq 0x17de4c
    cmp r2,#93
    b 0x17de18
 ''')<0x17dff0
 for j in range(3):
  off,_,n=struct.unpack_from('<III',out,16+16*j)
  h=0xa0+32*j
  if any(out[h:h+32]):out[h:h+32]=hashlib.sha256(out[off:off+n]).digest()
 return bytes(out)

def make():
 return {**{path(k,target(k)):build_model(k)for k in refs()},BASE:datafile(),f.SUB:runtime_fix()}
if __name__=='__main__':
 print([(n[-21:],len(b))for n,b in make().items()])
