from base import *
def pel(b):
 assert b[:4]==b'PEL\0'
 i=8;out=[]
 for j in range(3):
  a=[]
  num=u(b,i);i+=4
  for k in range(num):
   p=i+1+b[i]
   a.append((h(b,p+50),b[i+1:p].decode().replace('\\','/'),p))
   i=p+162
  out.append(a)
 assert i==len(b)
 return out

PEL=0x5a525c16
EFL=0x6d5ae854
COMMON='effect/pel/em/em042_00c'
UNIQUE=('effect/pel/em/em042_12u','effect/pel/em/em042_00u')
MOTION='effect/psl/enemy/em042/em042_00/mot/em042_00_2'
SMOKE='effect/em/em010/em010_12_019'
GRIT='effect/em/em055/em055_12_007'
BASE='effect/em/em042/em042_'
DRY={0,1,2,3,6,10,11,12,33,34,40,41}
BURST={2,3,6,10,40,41}
# EFL directory words are relative pointers. The first points to the
# generator, whose first word is the element mask. The second selects
# a unit. Leave all linked offsets, timing and particle curves in place.
def units(d):
 assert d[:4]==b'EFL\0' and len(d)==48+u(d,8)
 for i in range(h(d,16)):
  a=48+16*i
  p=48+(u(d,a)>>8);w=u(d,a+4);v=48+(w>>8)
  assert p+4<=len(d) and v+80<=len(d)
  yield i,p,w&255,v

def effects(src):
 smoke,grit=src[SMOKE],src[GRIT]
 assert [u(grit,p) for _,p,_,_ in units(grit)]==[2,1,1,2,1]
 assert [u(smoke,p) for _,p,_,_ in units(smoke)]==[0xffffffff,1]
 # Rebuild the actual particle sets, including the second group on the
 # shell ending. Only use the warm dust/smoke already packed with Sand.
 # Let the small dust puff play under both the impact and the
 # dissipating grit. Neither group starts another twister.
 ending=bytearray(grit)
 _,p,_,v=list(units(grit))[4]
 assert grit[v+92:v+101]==b'cm100_008'
 struct.pack_into('<I',ending,p,3)
 result={1:grit,2:bytes(ending),4:smoke,5:smoke}
 # Keep both left and right attack masks live. Split the multi-post
 # landing into small separate puffs rather than stacking full blasts.
 d=bytearray(grit)
 for j,p,typ,v in units(grit):
  mask=[0x800|0x1000,2,2,0x800|0x1000,1|0x400][j]
  struct.pack_into('<I',d,p,mask)
 result[6]=bytes(d)
 for i,keep in [(0,6),(3,4)]:
  d=bytearray(src[BASE+'12_%03d'%i])
  # Vortex and flight retain their actual twister mesh. Exclude the
  # final fleck and billboard layers from the posted mask.
  assert h(d,16)=={0:8,3:5}[i]
  for j,p,typ,v in units(d):
   if j>=keep:struct.pack_into('<I',d,p,0x80000000)
  result[i]=bytes(d)
 return {BASE+f'{variant:02}_{i:03}':v for i,v in result.items() for variant in (0,12)}

def record(name,body):
 path=name.replace('/',chr(92)).encode()
 assert len(body)==162
 return bytes([len(path)])+path+bytes(body)
def dry(d):
 # GU PEL record starts after the two-byte marker. Use an explicit
 # multiply with opaque alpha, avoiding the shared ground colour table.
 d[2+0x56]=0
 d[2+0x60:2+0x64]=bytes([255,231,198,255])
 d[2+0x64:2+0x68]=bytes(4)
 d[2+0x70]=1;d[2+0x71]=2;d[2+0x73]=0

def lists(b,common):
 groups=pel(b)
 assert list(map(len,groups))==[0,18,19]
 out=bytearray(b[:8])
 for idx,group in enumerate(groups):
  encoded=[]
  for id,name,p in group:
   d=bytearray(b[p:p+162])
   if idx==1 or (idx==2 and id in (10,20,21,30)):
    dry(d)
    if idx==2 and id in (10,30):
     struct.pack_into('<I',d,74,0x7fffffff)
   encoded.append(record(name,d))
  if idx==1:
   # The jump clips also post shared ground contacts. Copy only the
   # attack contacts to private IDs with the same transforms/joints.
   extra={j:p for j,_,p in pel(common)[1] if j in DRY}
   assert set(extra)==DRY
   for id,p in sorted(extra.items()):
    d=bytearray(common[p:p+162]);dry(d)
    struct.pack_into('<H',d,50,500+id)
    struct.pack_into('<I',d,74,1 if id in BURST else 2)
    encoded.append(record(GRIT if id in BURST else SMOKE,d))
  out.extend(struct.pack('<I',len(encoded))+b''.join(encoded))
 assert list(map(len,pel(out)))==[0,30,19]
 return bytes(out)

def slots(b):
 assert b[:4]==b'PSL\0' and h(b,4)==2
 for i in range(h(b,6)):
  a=u(b,8+4*i)
  if not a:continue
  d=u(b,a+8)
  for j in range(32):
   k=d+68+4*j;p=d+4+2*j
   if u(b,k):yield i,j,k,p
def motion(b):
 # Preserve all event frame runs, bitmasks and slots, including secondary
 # events in the mirrored motions. Do not change idle or walk lists.
 d=bytearray(b);seen=set()
 for i,j,k,p in slots(b):
  if u(b,k)==3:
   id=h(b,p);seen.add(id)
   struct.pack_into('<I',d,k,4)
   struct.pack_into('<H',d,p,500+id)
 assert seen==DRY
 return bytes(d)
def attack(b):
 assert b[:4]==b'HDS\0' and len(b)==72 and u(b,8)==1
 assert h(b,22)==21 and u(b,28)==1 and not any(b[32:34]+b[40:46])
 d=bytearray(b)
 # The reaction type is independent of the packed flags. Use ordinary
 # physical knockback for the moving projectile and grounded follow-up.
 struct.pack_into('<H',d,16+6,1)
 return bytes(d)

def check(old,rows):
 assert [(k,t)for k,t,b in old]==[(k,t)for k,t,b in rows]
 data={(k,t):d for k,t,d in rows}
 assert len(rows)==len(data)
 order={(k,t):j for j,(k,t,_) in enumerate(rows)}
 active={}
 allowed={'cm101_000','cm150_003','cm202_022_g','cm102_003','cm100_008','em042_00_000'}
 assert data[UNIQUE[0],PEL]==data[UNIQUE[1],PEL]
 for key in UNIQUE:
  b=data[key,PEL]
  for idx,group in enumerate(pel(b)):
   for id,name,p in group:
    assert (name,EFL) in data
    if idx!=1 and not(idx==2 and id in (10,20,21,30)):continue
    assert order[name,EFL]<order[key,PEL]
    fx=data[name,EFL]; mask=u(b,p+74)
    assert b[p+114:p+118]==b'\x01\x02\0\0' and b[p+88]==0
    refs=[]
    for j,g,kind,v in units(fx):
     if not u(fx,g)&mask:continue
     assert kind==5,(id,name,j,kind)
     path=fx[v+80:v+160].split(b'\0')[0].decode().replace(chr(92),'/')
     assert path.startswith('effect/base/') and path[12:] in allowed,(id,path)
     assert order[path,MOD]<order[name,EFL]
     assert order[path,MRL]<order[name,EFL]
     textures=re.findall(rb'effect\\base\\[a-zA-Z0-9_]+',data[path,MRL])
     assert textures and all((ref.decode().replace(chr(92),'/'),TEX)in data for ref in textures)
     for c in (v+72,v+76):
      r,g0,b0=fx[c:c+3];assert r>=g0>=b0
     refs.append(path[12:])
    assert len(refs)>0,(id,name)
    assert ('em042_00_000'in refs)==(idx==2 and id in (10,30))
    active[idx,id]=refs
 for j in range(7):
  assert data[BASE+'00_%03d'%j,EFL]==data[BASE+'12_%03d'%j,EFL]
 for i in (20,21):
  assert 'cm100_008' in active[2,i]
  print('Sand tornado event',i,'active layers',', '.join(active[2,i]))
 print('Sand tornado flight and field. Twister preserved. Active layers',len(active[2,10]),len(active[2,30]))
 # Decode the actual animation timelines, including secondary slots.
 psl=next(b for k,t,b in rows if k==MOTION)
 original=next(b for k,t,b in old if k==MOTION)
 anims=set();contacts=Counter()
 for i,j,k,p in slots(psl):
  assert u(psl,k)==4 and (1,h(psl,p)) in active
  a=u(psl,8+4*i);s=u(psl,a+8)+0x144
  n,events=struct.unpack_from('<II',psl,s)
  assert psl[events:events+8*n]==original[events:events+8*n]
  if any(u(psl,events+8*m)&(1<<j)for m in range(n)):
   anims.add(i);contacts[h(psl,p)]+=1
 assert {320,321,324,325,330,331,332,340,341,342}.issubset(contacts)
 assert set(contacts)=={j for l,j in active if l==1}
 print('Sand attack timelines.',len(anims),'clips,',len(contacts),'effect IDs resolved to dry models. Idle and walk lists unchanged.')
 hits=0;body=0;defs=0
 for (k,t,b),(_,_,c) in zip(old,rows):
  if b!=c:assert k==MOTION or k in UNIQUE or t==EFL and k.startswith(BASE) or b[:4]==b'HDS\0'
  if c[:4]==b'HDS\0':
   assert k.startswith('shell/em/em042_')
   assert c==b[:22]+b'\x01\x00'+b[24:] and u(c,28)==1
   assert not any(c[32:34]+c[40:46]);hits+=1
  if c[:4]==b'HDE\0':
   for p in range(16,len(c),32):
    assert h(c,p+6)!=21 and u(c,p+12) in (0,1) and c[p+17]==0
    body+=1
  if t==0x1eb12c38 and k.startswith('shell/em/em042_'):
   ids=[obj['uniqueId']for obj in xfs.walk(xfs.parse(c)) if 'uniqueId'in obj]
   assert ids==([30] if '_01_ef' in k else [10,20,21,20])
   assert all((2,j)in active for j in ids);defs+=1
 assert (hits,body,defs)==(4,47,4)
 print('Sand. 4 moving/grounded hit tables use reaction 1, with timing, damage and hit sizes intact. 47 physical attack entries checked. Both effect lists and 4 shell event records resolved.')

def build():
 rows=items(SAND)
 src={k:b for k,t,b in rows if t in (PEL,EFL)}
 e=effects(src)
 assert len(e)==14 and e.keys()<=src.keys()
 out=[]
 for k,t,b in rows:
  if k in UNIQUE and t==PEL:b=lists(b,src[COMMON])
  elif k==MOTION:b=motion(b)
  elif k in e and t==EFL:b=e[k]
  elif b[:4]==b'HDS\0':b=attack(b)
  out.append((k,t,b))
 raw=pack(out)
 decoded=list(arc(raw));assert decoded==out
 check(rows,decoded)
 return raw
if __name__=='__main__':build()
