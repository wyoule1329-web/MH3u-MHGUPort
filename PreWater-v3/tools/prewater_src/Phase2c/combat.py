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

def rewards(b):
 assert len(b)==468 and h(b,4)==42
 out=bytearray(b);p=42;loot=[]
 for i,count in enumerate(b[24:42]):
  if not count:continue
  total=0
  for j in range(count):
   odds,num,item=struct.unpack_from('<BBH',b,p);total+=odds
   if item==467:
    loot.append((i,odds))
    struct.pack_into('<H',out,p+2,{0:3287,1:3288}[i])
   p+=4
  assert total==100 and b[p]==255
  p+=4
 assert loot==[(0,21),(1,10)]
 return bytes(out)

def module():
 data=bytearray(core);used=set()
 assert hashlib.sha256(core).hexdigest()=='27d609feac6bf63d0149ab0c0026a2dc62b729e74a1ca2e134437ed8a6d7d4e3'
 def put(a,new,old=None):
  enc=lambda s:asm(a,s) if type(s)==str else s
  v=enc(new);prev=enc(old) if old!=None else bytes(len(v))
  assert len(v)==len(prev) and data[256+a:256+a+len(v)]==prev,hex(a)
  assert used.isdisjoint(range(a,a+len(v)))
  used.update(range(a,a+len(v)));data[a+256:a+256+len(v)]=v
  return a+len(v)
 b=core[256+0x17d400:256+0x17d400+468]
 put(0x17d400,rewards(b),b)
 # The old fallback always sent five quills with a custom pitch. Use
 # the 3/5 native sets on Green only, including their stock launch offsets.
 # Remember the emitting actor only for the duration of the synchronous fan.
 put(0x176f14,'b 0x177800','mov r2,#3')
 assert put(0x177800,"""
 ldrb r1,[r7,#0x518]
 cmp r1,#1
 moveq r2,#3
 movne r2,#0
 str r4,[r6,#24]
 bl 0x180b60
 mov r0,#0
 str r0,[r6,#24]
 b 0x178d80
 """)<0x177840
 put(0x180c9c,'bl 0x177840','bl 0x176200')
 assert put(0x177840,relative('r2',0x177840,GSTATE)+"""
 ldr r2,[r2,#24]
 cmp r2,r4
 bne 0x176200
 str r8,[r1,#8]
 bx lr
 """)<0x177880
 # Green uses the normal Narga profile for direction, pitch, spawn
 # position and speed. Keep the separate Lucent aim correction.
 put(0x180d60,'bl 0x177880','bl 0x176280')
 assert put(0x177880,relative('r2',0x177880,GSTATE)+"""
 ldr r2,[r2,#24]
 cmp r2,r4
 bne 0x176280
 add r8,r8,#1
 bx lr
 """)<0x177900
 for j in range(3):
  start,va,n=struct.unpack_from('<III',data,16+j*16);p=160+32*j
  if any(data[p:p+32]):
   assert core[p:p+32]==hashlib.sha256(core[start:start+n]).digest()
   data[p:p+32]=hashlib.sha256(data[start:start+n]).digest()
 return bytes(data)

def steel():
 def handle(k,t,b):
  if not k.endswith('/em045_00_dtbparts'):return b
  assert struct.unpack_from('<BBHf4B',b,89)==(0,4,0,450.,0,255,0,0)
  assert struct.unpack_from('<BBHf4B',b,101)==(1,1,0,200.,0,255,0,0)
  return b[:90]+bytes([3])+b[91:]
 return replace(STEEL,handle)

def sandloot(b):
 assert h(b,44)==h(b,84)==467 and len(b)==346
 out=bytearray(b)
 # 17% body, 10% shiny. Preserve the separate severed tail table.
 for off,new in [(44,3289),(84,3288)]:struct.pack_into('<H',out,off,new)
 return bytes(out)

def recolor(b):
 d=bytearray(b);cnt=0
 for w in {u(b,52+i*16)for i in range(h(b,16))}:
  if w&255!=5:continue
  p=48+(w>>8)
  if not b[p+80:].startswith(b'effect\\base\\em037_00_000\0'):continue
  cnt+=1; keys=[p+72,p+76];off=h(b,p+66)
  if off:
   a=p+off
   assert b[a]<12
   for i in range(b[a]):keys.extend([a+12*i+8,a+12*i+12])
  for i in keys:
   lum=max(b[i:i+3])
   d[i:i+3]=bytes([round(.54*lum),lum,round(.32*lum)])
 assert cnt in [1,2]
 return bytes(d).replace(b'effect\\base\\em037_00_000',b'effect\\base\\em037_12_000')

def green():
 # Use a local mesh / material / texture chain so the engine cannot
 # pick the already loaded blue base model. Keep the PEL indices intact.
 native={(k,t):b for k,t,b in arc((gu/'arc/enemy/em037_00.arc').read_bytes())}
 base='effect/base/em037_00_000'
 source=items(GREEN);out=[];custom=[]
 for k,t,b in source:
  if k.startswith(base):
   n=k.replace('em037_00','em037_12')
   c=b
   if t==TEX:
    arr=tex.decode(native[k,t]).copy()
    val=arr[:,:,:3].max(2)[:,:,None].astype(float)
    arr[:,:,:3]=np.minimum(255,val*[.57,1.14,.30]).astype('u1')
    c=encode(b,arr)
    pix=tex.decode(c);mean=pix[pix[:,:,3]>128,:3].mean(0)
    assert mean[1]>mean[0]*1.7 and mean[1]>mean[2]*2.7
    print('Green quill, visible RGB mean',mean.round(1))
   elif t==MRL:
    c=b.replace(b'em037_00_000_HQ_NOMIP',b'em037_12_000_HQ_NOMIP');assert c!=b
   else:assert t==MOD
   custom.append((n,t,c))
  if t==0x6d5ae854 and k.endswith(('em037_00_002','em037_00_007')):
   b=recolor(native[k,t])
  out.append((k,t,b))
 assert len(custom)==3
 out.extend(custom)
 d=pack(out)
 assert list(arc(d))==out
 check={(k,t):b for k,t,b in out}
 for i in range(8):
  k=family(0,12)+'_sh%03d'%i
  b=check[k,0x496f8f22]
  assert b==native[k.replace('em037_12','em037_00'),0x496f8f22]
  assert sf(u(b,56))==[-20,0,20,-40,-20,0,20,40][i] and sf(u(b,52))==0
  assert abs(sf(u(b,60))-[65.,62.4,63.7][i%3])<.01 and sf(u(b,64))==400.
 print('Green normal and enraged shot profiles 0..7 match GU byte-for-byte.')
 return d
if __name__=='__main__':module();green();steel()
