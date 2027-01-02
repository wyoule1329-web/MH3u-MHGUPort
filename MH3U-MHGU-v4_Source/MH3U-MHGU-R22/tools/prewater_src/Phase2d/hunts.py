from base import *
from runtime import asm,relative
from lease import engine
GSTATE=0x2504c0
Q=11369
RAM=0x250440
FAMILY=0x1763448
V00=0x17554e8
V01=0x17556a0
DEF=0x4aa69872
CTX=0x24d380
def hashpath(n):
 return zlib.crc32(n.replace('/',chr(92)).encode())^0xffffffff
def family(k,variant=2):
 return f'shell/em/em037_{variant:02}_shell{k:02}/em037_{variant:02}_{k:02}'
def imm(reg,v,cond=''):
 return f'movw{cond} {reg},#{v&65535}\nmovt{cond} {reg},#{v>>16}\n'
def f32(v):return struct.unpack('<I',struct.pack('<f',v))[0]

# Slot identifiers are the installed PreWater G-rank items.
green={1124:3281,1126:3282,1135:3280,2129:3281}
rust={1099:3285,1100:3285,1103:3284,1104:3284,1106:3286,2129:3284}
roster=[(GREEN,11294,37,0x181200,green,1134),(RUST,11251,55,0x17d200,rust,1105)]
def swap(b,offsets,mapping,exception):
 old=bytes(b);out=bytearray(b)
 allowed=set(mapping.values())|{exception,3283 if exception==1134 else 3285}
 n=0
 for off in offsets:
  item=h(old,off)
  dest=mapping.get(item,item)
  assert dest in allowed,(item,off)
  if item!=dest:
   struct.pack_into('<H',out,off,dest);n+=1
 assert n
 return bytes(out)
def bonus(b,host,mapping,exc):
 assert h(b,4)==host and len(b)==468
 row=42;indices=[]
 for count in b[24:42]:
  if not count:continue
  assert sum(b[row:row+4*count:4])==100
  indices.extend(row+4*j+2 for j in range(count))
  row+=4*count
  assert b[row]==255;row+=4
 return swap(b,indices,mapping,exc)
def module():
 data=bytearray(core)
 # Add Area 4 to the Sandy Plains startup mask while keeping Area 8.
 at=0x17c11c
 assert data[at+256:at+260]==asm(at,"moveq r3,#0x40")
 data[at+256:at+260]=asm(at,"moveq r3,#0x50")
 assert hashlib.sha256(core).hexdigest()==files[CORE][3]
 for _,q,host,offset,changes,exc in roster:
  p=offset+256
  data[p:p+468]=bonus(core[p:p+468],host,changes,exc)
 # Phase 2c routed manual shots through the forward-facing setup.
 # Return the observer's tail-originated calls to the tested 2b setup.
 # Stock requests run first. Keep the 3/5 selection and success guard.
 for a,old,new in [(0x180c9c,0x177840,0x176200),(0x180d60,0x177880,0x176280)]:
  assert data[256+a:260+a]==asm(a,'bl '+hex(old))
  data[256+a:260+a]=asm(a,'bl '+hex(new))
 for j in range(3):
  start,va,n=struct.unpack_from('<III',data,16+j*16);p=160+32*j
  if any(data[p:p+32]):
   assert core[p:p+32]==hashlib.sha256(core[start:start+n]).digest()
   data[p:p+32]=hashlib.sha256(data[start:start+n]).digest()
 return bytes(data)
@lru_cache(None)
def original(host):
 return {(k,t):b for k,t,b in arc((gu/f'arc/enemy/em{host:03}_00.arc').read_bytes())}
def green_actor(loot):
 native=original(37)
 out=[]
 # Bind to the existing GU quill texture in the original load order.
 # Retain our green RGB, original silhouette and timing.
 path='effect/base/em037_00_000_HQ_NOMIP'
 greenkey=path.replace('037_00','037_12')
 rows=items(GREEN);c=next(b for k,t,b in rows if k==greenkey and t==TEX)
 for k,t,b in rows:
  if k.startswith('effect/base/em037_12_000'):continue
  if k==path and t==TEX:b=c
  if t==0x6d5ae854 and k.endswith(('em037_00_002','em037_00_007')):
   b=native[k,t]
   assert b'effect\\base\\em037_00_000' in b
  if k==family(0,12)+'_hitdata':
   b=native[family(0,0)+'_hitdata',t]
  out.append((k,t,loot(k,t,b)))
 data={(k,t):b for k,t,b in out}
 assert len(data)==len(out)
 for (k,t),b in native.items():
  if k.startswith(('shell/','effect/')) and k!=path:assert data[k,t]==b,k
  if k.startswith('shell/') and t!=DEF:assert data[k.replace('em037_00','em037_12'),t]==b,k
 for q in ('007','002'):
  key='effect/em/em037/em037_00_'+q
  assert data[key,0x6d5ae854]==native[key,0x6d5ae854]
  assert ('em037_00_'+q).encode() in data['effect/pel/em/em037_00u',0x5a525c16]
  assert list(data).index(('effect/base/em037_00_000',MOD))<list(data).index((key,0x6d5ae854))
 pix=tex.decode(c);rgb=pix[pix[:,:,3]>128,:3].mean(0)
 assert rgb[1]>1.7*rgb[0] and rgb[1]>2.7*rgb[2]
 print('Green. GU stock shell, PEL, model and effect data checked. Quill texture visible RGB',rgb.round(1))
 packed=pack(out);assert list(arc(packed))==out
 return packed
def build():
 result={CORE:module()}
 for actor,q,host,offset,mapping,exc in roster:
  def loot(k,t,b):
   if '/hagi/hagi_s4_' not in k:return b
   assert len(b)==346
   ids=[i+2 for i in range(26,len(b),4) if b[i] not in (0,255)]
   return swap(b,ids,mapping,exc)
  def quest(k,t,b):
   if '/rem/' not in k or not b[9]:return b
   assert sum(b[27:24+4*b[9]:4])==100
   return swap(b,range(24,24+4*b[9],4),mapping,exc)
  result[actor]=green_actor(loot) if host==37 else replace(actor,loot)
  result[qarc(q)]=replace(qarc(q),quest)
  print(q,'G-rank carves, drops, bonuses and both reward lines restricted. Exception',exc)
 return result
if __name__=='__main__':
 import checkshots,priorchecks2c as r
 b=build()[CORE];checkshots.combat(b);r.paths(b);r.records(b);r.frame_test(b)
