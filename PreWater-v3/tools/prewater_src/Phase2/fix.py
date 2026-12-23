"""Phase 2 for the NoSwim PreWater V2 install. Build from locked local inputs."""
from base import *
from runtime import asm,relative
CV=(11197,*range(11263,11277),11293)
ADD=(*range(11263,11276),11293)
# (quest, host, in-memory Notes key, icon within the third sheet).
# A second alias with the same artwork is used for Lucent in the Notes.
BOSSES=[
 (11156,85,0x255,32),(11158,44,0x12c,33),(11295,49,0x131,34),
 (11299,46,0x12e,35),(11369,37,0xd25,37),(11276,85,0xd55,38),
 (11277,47,0xd2f,39),(11293,45,0xc2d,42),(11294,37,0xc25,43),
 (11251,55,0xc37,44),(11252,42,0xc2a,45)]
IPS=next(n for n in files if n.endswith('.ips'))
def camera(b):
 r=xfs.parse(b)
 assert xfs.build(b,r)==b
 group=r['mDataArray']
 trigger=group['mpArray']
 assert trigger['cmnData.camType']==0 and sf(trigger['panParam.fov'])==50
 assert struct.unpack('<3f',trigger['panParam.camPos'].to_bytes(12,'little'))==(-500,780,430)
 # Retain the camera bank and its schema. Drop the single inherited pan.
 group['mpArray']=[]
 out=xfs.build(b,r)
 assert xfs.parse(out)==r and xfs.defs(out)[0]==len(list(xfs.walk(r)))
 return out

def transform(source,replace):
 rows=list(arc(source)); result=[]; used=set()
 for n,t,d in rows:
  if n in replace:
   assert n not in used
   used.add(n)
   d=replace[n]
  result.append((n,t,d))
 assert used==set(replace) and len(result)==len(rows)
 data=pack(result)
 assert list(arc(data))==result
 return data

def maps():
 out={}
 for m in (40,42):
  n=mp(m)
  a=get(n)
  (key,old),=[(p,b) for p,t,b in arc(a) if p.endswith('/m05a00d-cam')]
  out[n]=transform(a,{key:camera(old)})
  print('Map',m,'removed 1 camp pan. All other entries identical.')
 return out

def spawn(q):
 return next((n,b)for n,t,b in arc(get(qarc(q))) if n.endswith('/z_m05d_%05d'%q))
def quests():
 out={}
 ref=spawn(11276)[1]
 assert spawn(11197)[1]==ref
 ids={int(n[-11:-4])for n in files if '/questData_'in n and n.endswith('.ext') and qarc(int(n[-11:-4]))in files}
 found={q for q in ids if any('/z_m05d_'in n and len(b)==910 for n,t,b in arc(get(qarc(q))))}
 assert found==set(CV),found
 for q in CV:
  path=qarc(q)
  key,old=spawn(q)
  texts={n:b for n,t,b in arc(get(path))if '/questData_' in n and n[-3:] in ('eng','ger','fre','ita','spa','chS','chT')}
  assert len(texts)==7
  if q not in ADD:
   assert old==ref and all(b'Ioprey' not in b for b in texts.values())
   continue
  assert len(old)==len(ref) and [(i,o,w) for i,(o,w) in enumerate(zip(old,ref))if o!=w]==[(74,11,34),(110,11,34)]
  changes={key:ref}
  for n,b in texts.items():
   target=NX+n+'.gmd'
   assert b==get(target)
   d=b
   for a,c in [('Ioprey','Wroggi'),('紅速龍','毒狗龍'),('红速龙','毒狗龙')]:
    d=d.replace(a.encode(),c.encode())
   assert d!=b and len(d)==len(b) and u(d,32)==len(d)-58
   changes[n]=d
   out[target]=d
  out[path]=transform(get(path),changes)
 assert len(out)==14*8
 print('16 Coastal Volcano quests. Changed 28 spawn entries and 98 paired language records.')
 return out

# Quest guards for the small actor resource and its display name.
def wroggi(actor,scratch,yes,no):
 return f"""
 movw {scratch},#0x1022
 cmp {actor},{scratch}
 bne {no}
 movw {scratch},#11197
 cmp r0,{scratch}
 beq {yes}
 movw {scratch},#11293
 cmp r0,{scratch}
 beq {yes}
 movw {scratch},#11263
 sub {scratch},r0,{scratch}
 cmp {scratch},#13
 bls {yes}
 b {no}
 """
# Result calls in uUIResult and the associated aResult routines. Keep the
# Notes list, equipment screens, HUD and quest board on their existing paths.
def result_caller(at,lr,other):
 # Use main-relative offsets, independent of the process load address.
 return relative('ip',at,0x380000-0x2715000)+f"""
 sub ip,{lr},ip
 lsr ip,ip,#16
 cmp ip,#0
 cmpne ip,#4
 bne {other}
 """
def record():
 # r1 is the monster ID. The original lookup already handles Notes aliases.
 # For the quest-only host IDs, use the quest's own atlas cell. Do not
 # treat a borrowed slot as Great Wroggi unless leased to Great Baggi.
 text=result_caller(0x176800,'lr','0x17fd00')+'''
 push {r0,r1,r4,lr}
 mov r4,r1
 bl 0x108c0
 movw r2,#11276
 cmp r0,r2
 bne direct
 movw r2,#0x255
 cmp r4,r2
 beq wroggi
 movw r2,#0x1064
 sub r2,r4,r2
 cmp r2,#6
 bhi direct
 '''
 at=0x176800+4*len([s for s in text.splitlines()if s.strip()])
 text+=relative('ip',at,0x1b1cb0)+'''
 ldrsb r2,[ip,r2]
 cmp r2,#40
 bne original
 wroggi:
 mov r2,#234
 b select
 direct:
 '''
 text+='movw r2,#11369\ncmp r0,r2\nmovweq r2,#0x225\ncmpeq r4,r2\nmoveq r2,#233\nbeq select\n'
 for q,host,alias,cell in BOSSES:
  assert get(qdata(q))[214]==200+cell and h(get(qdata(q)),100)==host
  text+=f'movw r2,#{q}\ncmp r0,r2\ncmpeq r4,#{host}\nmoveq r2,#{196+cell}\nbeq select\n'
 text+='''
 original:
 pop {r0,r1,r4,lr}
 b 0x17fd00
 select:
 pop {r0,r1,r4,lr}
 mov r0,r2
 bx lr
 '''
 return text

# If a saved base icon is already in the result sprite, also correct it
# immediately before the stock DE binding. The engine's target camera has
# its own handler and uses a different caller. Already-correct IDs pass.
def sprite():
 # UI helpers may live outside the two result code regions. Verify the
 # UI object's vtable against both GU and Definitive's result_new_c copy.
 assert u(core,256+0x48ef8)+0x48edc+16==0x22f518
 text=relative('ip',0x176a00,0x175332c-0x2715000)+"""
 ldr r2,[r0]
 cmp r2,#0
 beq 0x180ac0
 ldr r1,[r2]
 cmp r1,ip
 beq is_result
 """+relative('ip',0x176a24,0x22f518)+"""
 cmp r1,ip
 beq is_result
 ldr r2,[r0,#28]
 """+result_caller(0x176a3c,'r2','0x180ac0')+"""
 is_result:"""+'''
 push {r4,lr}
 mov r4,r0
 bl 0x108c0
 ldr r1,[r4,#12]
 '''
 for quest,prior,icon in [(11369,31,233),(11294,31,239),(11293,36,238),
                          (11251,42,240),(11252,123,241),(11252,125,241),
                          (11276,228,234),(11277,39,235),
                          (11156,70,228),(11158,126,229),(11295,40,230),(11299,38,231)]:
  text+=f'movw r2,#{quest}\ncmp r0,r2\ncmpeq r1,#{prior}\nmoveq r1,#{icon}\n'
 text+='''
 str r1,[r4,#12]
 mov r0,r4
 pop {r4,lr}
 b 0x180ac0
 '''
 return text

def module():
 data=bytearray(core); used=set()
 def put(a,new,old=None):
  enc=lambda s:asm(a,s) if type(s)==str else s
  v=enc(new)
  prev=enc(old) if old!=None else bytes(len(v))
  assert len(v)==len(prev) and data[256+a:256+a+len(v)]==prev,hex(a)
  assert used.isdisjoint(range(a,a+len(v)))
  used.update(range(a,a+len(v)))
  data[a+256:a+256+len(v)]=v
  return a+len(v)
 assert put(0x176800,record())<=0x176a00
 put(0x17fcf0,'b 0x176800','b 0x17fd00')
 assert put(0x176a00,sprite())<=0x176c00
 put(0x180200,'b 0x176a00','b 0x180ac0')
 put(0x182a60,'b 0x176d00','movw r3,#11197')
 put(0x182a80,'b 0x176d50','movw r2,#11197')
 assert put(0x176d00,wroggi('r2','r3','0x17f24c','0x180700'))<=0x176d50
 assert put(0x176d50,wroggi('r1','r2','0x17f334','0x1807c0'))<=0x176e00
 # Copy all live rows before adding small Wroggi. Preserve unrelated tallies.
 rows=core[256+0x17dc80:256+0x17dc80+60]
 assert struct.unpack_from('<HHH',rows,54)==(11197,0x1022,0x1d22)
 assert core[256+0x17dc80+60:256+0x17dc80+66]==bytes(6)
 assert put(0x176c00,rows+b''.join(struct.pack('<HHH',q,0x1022,0x1d22)for q in ADD)+bytes(6))<=0x176d00
 put(0x17d800,relative('r3',0x17d800,0x176c00),relative('r3',0x17d800,0x17dc80))
 for j in range(3):
  start,va,n=struct.unpack_from('<III',data,16+j*16)
  p=160+j*32
  if any(data[p:p+32]):
   assert core[p:p+32]==hashlib.sha256(core[start:start+n]).digest()
   data[p:p+32]=hashlib.sha256(data[start:start+n]).digest()
 assert len(data)==len(core)
 return bytes(data)
if __name__=='__main__':
 print('Built module',len(module()))
 print('Built quest files',len(quests()))
