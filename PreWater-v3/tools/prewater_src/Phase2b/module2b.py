from base import *
from runtime import asm,relative
from fix import BOSSES
# Private, zero-filled alignment gap after the two path buffers and
# before the list at 250500. No changes to saves or registry layout.
GSTATE=0x2504c0
SCREEN=0x2504e0
RAM=0x250440
FAMILY=0x1763448
V00=0x17554e8
V01=0x17556a0
Q=11369
DEF=0x4aa69872
def hashpath(n):
 return zlib.crc32(n.replace('/',chr(92)).encode())^0xffffffff
def family(k,variant=2):
 return f'shell/em/em037_{variant:02}_shell{k:02}/em037_{variant:02}_{k:02}'
CTX=0x24d380 # actor, record, ticks left, sharpen serial+1, spin acknowledgement
def imm(reg,v,cond=''):
 return f'movw{cond} {reg},#{v&65535}\nmovt{cond} {reg},#{v>>16}\n'
def f32(v):return struct.unpack('<I',struct.pack('<f',v))[0]
def green_code(put):
 # After native motion, once the Nargacuga actor, record pointer and
 # current quest have been read. Preserve the old Lucent route.
 put(0x178c44,'b 0x176e00','movw r1,#11369')
 assert put(0x176e00,f"""
 movw r1,#11294
 cmp r0,r1
 movwne r1,#11369
 bne 0x178c48
 {relative('r6',0x176e10,GSTATE)}
 cmp r7,#0
 beq clear
 ldr r1,[r7,#0x370]
 cmp r1,#0
 ble clear
 ldrb r1,[r7,#0x2c0]
 sub r1,r1,#1
 cmp r1,#1
 bhi clear
 ldr r0,[r6]
 cmp r0,r4
 ldreq r0,[r6,#4]
 cmpeq r0,r7
 beq action
 str r4,[r6]
 str r7,[r6,#4]
 mov r0,#0
 str r0,[r6,#8]
 str r0,[r6,#12]
 str r0,[r6,#16]
 action:
 movw r1,#0x73e0
 add r1,r1,r4
 ldrb r8,[r1]
 ldrb r9,[r1,#1]
 ldrh r10,[r1,#8]
 add r10,r10,#1
 cmp r8,#7
 bne 0x178d80
 ldr r0,[r4,#0x500]
 cmp r9,#1
 beq toss
 cmp r9,#8
 cmpne r9,#9
 cmpne r9,#115
 cmpne r9,#116
 beq overhead
 cmp r9,#119
 blo 0x178d80
 cmp r9,#126
 bhi 0x178d80
 overhead:
 ldrb r1,[r7,#0x1a1]
 cmp r1,#2
 bne 0x178d80
 {imm('r2',f32(54))}
 {imm('r3',f32(68))}
 b check
 toss:
 {imm('r2',f32(73))}
 {imm('r3',f32(90))}
 check:
 cmp r0,r2
 blo 0x178d80
 cmp r0,r3
 bhs 0x178d80
 ldr r0,[r6,#8]
 cmp r0,r10
 ldrne r0,[r6,#12]
 cmpne r0,r10
 beq 0x178d80
 str r10,[r6,#12]
 mov r2,#3
 bl 0x180b60
 b 0x178d80
 clear:
 mov r1,#0
 str r1,[r6]
 str r1,[r6,#16]
 b 0x178d80
 """)<=0x176fc0
 # Observe matching Green family 00, only accept positive completion.
 # r2 must stay the private Green family hash. No request table edits.
 put(0x181c40,'bne 0x176fc0','bxne lr')
 assert put(0x176fc0,f"""
 movw r1,#11294
 cmp r0,r1
 bxne lr
 {imm('r1',hashpath(family(0,12)))}
 cmp r2,r1
 bxne lr
 {relative('r1',0x176fdc,GSTATE)}
 ldr r0,[r1]
 cmp r0,r4
 bxne lr
 movw r0,#0x73e8
 ldrh r0,[r4,r0]
 add r0,r0,#1
 str r0,[r1,#16]
 bx lr
 """)<=0x177020
 put(0x6ddc,'bl 0x177020','bl 0x179170')
 assert put(0x177020,f"""
 {relative('r2',0x177020,GSTATE)}
 ldr r1,[r2,#16]
 cmp r1,#0
 beq 0x179170
 cmp r7,#0
 strne r1,[r2,#8]
 mov r1,#0
 str r1,[r2,#16]
 b 0x179170
 """)<=0x177060

SPECIAL={11369:31,11294:31,11293:36,11251:42,11252:125,11276:228,11277:39}
REG=0x1bce9c
PORTRAITS=0x177600
def route_rows():
 from lease import engine,M
 x=engine()
 def icon(i):return x.get(M+REG+4*i)
 rows={}
 for i in range(44):
  a=M+0x1b99dc+i*208
  if not x.get(a+128):continue
  q=x.get(a+20)
  idx=x.get(a+8)&65535
  rows[q]=(idx,icon(idx),icon(137+i))
 assert len(rows)==33
 for q,host,key,cell in BOSSES:
  if q not in SPECIAL: assert rows[q][2]==196+cell;continue
  idx,=[i for i in range(181) if icon(i)==SPECIAL[q]]
  rows[q]=(idx,icon(idx),196+cell)
 assert len(rows)==40
 return rows

def results_code(put):
 # Keep the matched quest with its result. A stock host is never
 # permanently relabeled. Restore the one table cell even on skip.
 rows=route_rows()
 table=b''.join(struct.pack('<HBBBxxx',q,*row) for q,row in rows.items())+bytes(8)
 assert put(PORTRAITS,table)<=0x177800
 # Snapshot the confirmed quest at the variant tally writer. Never use
 # the small Wroggi record to infer a large monster's portrait.
 put(0x17d8dc,'b 0x177080','ldrh r6,[r9,#4]')
 assert put(0x177080,relative('r2',0x177080,SCREEN)+"""
 ldrh r6,[r9,#4]
 cmp r5,#6
 strhs r0,[r2,#4]
 b 0x17d8e0
 """)<=0x1770a0
 # Record the live quest when GU constructs the results page. The game
 # can discard the quest manager before the Monster Log sprite is drawn.
 put(0x48ee4,'b 0x1770a0','str r1,[r0]')
 assert put(0x1770a0,relative('r3',0x1770a0,SCREEN)+"""
 str r1,[r0]
 push {r3,lr}
 bl 0x108c0
 pop {r3,lr}
 cmp r0,#0
 strne r0,[r3,#4]
 b 0x48ee8
 """)<=0x177100
 # Wrap the existing Definitive update (including the skip path) and
 # scope direct registry reads, ID and sprite calls to the same frame.
 # Avoid using a helper's return address to identify the owning screen.
 saved='push {r4-r10,fp,lr}'
 put(0x48ff4,'b 0x177100',saved)
 src=relative('r1',0x177100,SCREEN)+"""
 push {r4-r8,lr}
 mov r4,r0
 mov r5,r1
 ldr r8,[r5]
 bl 0x108c0
 cmp r0,#0
 ldreq r0,[r5,#4]
 str r0,[r5]
 str r0,[r5,#4]
 mov r6,#0
 cmp r0,#0
 beq run
 """
 def rel(src,r,to):return relative(r,0x177100+4*len([s for s in src.splitlines() if s.strip() and not s.strip().endswith(':')]),to)
 src+=rel(src,'r1',PORTRAITS)+"""
 search:
 ldrh r2,[r1]
 cmp r2,#0
 beq run
 cmp r2,r0
 addne r1,r1,#8
 bne search
 """
 src+=rel(src,'r2',REG)+"""
 ldrb r0,[r1,#2]
 ldrb r3,[r1,#3]
 ldr r7,[r2,r0,lsl #2]
 cmp r7,r3
 bne run
 add r6,r2,r0,lsl #2
 ldrb r0,[r1,#4]
 str r0,[r6]
 run:
 mov r0,r4
 bl original
 cmp r6,#0
 strne r7,[r6]
 str r8,[r5]
 pop {r4-r8,pc}
 original:
 """+saved+'\n b 0x48ff8'
 assert put(0x177100,src)<=0x177200
 # Prefer the active update, then the live manager. An immediately
 # preceding size write covers prebuilt sprites when the manager is gone.
 assert put(0x177200,relative('r2',0x177200,SCREEN)+"""
 ldr r0,[r2]
 cmp r0,#0
 bxne lr
 push {r2,lr}
 bl 0x108c0
 pop {r2,lr}
 cmp r0,#0
 ldreq r0,[r2,#4]
 bx lr
 """)<=0x177240
 # Cached quest may only be consumed by result helpers. Once in another
 # quest the per-frame actor callback retires it.
 put(0x178a00,'b 0x177240',relative('r3',0x178a00,0x24d348).splitlines()[0])
 assert put(0x177240,relative('r3',0x177240,SCREEN)+"""
 mov r2,#0
 str r2,[r3,#4]
 """+relative('r3',0x177254,0x24d348)+'b 0x178a0c')<=0x177280
 # ID lookup and final sprite bind. Existing aliases still take priority.
 # Respect the Notes, map and HUD routes outside an actual results update.
 put(0x176800,'b 0x177280',relative('ip',0x176800,0x380000-0x2715000).splitlines()[0])
 put(0x176a58,'bne 0x177300','bne 0x180ac0')
 put(0x176828,'bl 0x177380','bl 0x108c0')
 put(0x176a64,'bl 0x177200','bl 0x108c0')
 for start,lr,yes,no in [(0x177280,'lr',0x176820,0x17fd00),(0x177300,'r2',0x176a5c,0x180ac0)]:
  # Known result callers also keep access to the captured quest ID.
  assert put(start,relative('ip',start,SCREEN)+f"""
  ldr ip,[ip]
  cmp ip,#0
  bne {yes}
  """+relative('ip',start+24,-0x2715000)+f"""
  sub ip,{lr},ip
  lsr ip,ip,#16
  cmp ip,#0x38
  cmpne ip,#0x3c
  beq {yes}
  cmp ip,#0x55
  cmpne ip,#0x56
  cmpne ip,#0x61
  beq {no}
  push {{r0-r3,ip,lr}}
  bl 0x108c0
  cmp r0,#0
  pop {{r0-r3,ip,lr}}
  bne {yes}
  b {no}
  """)<=start+128
 # Normalize high bits passed alongside a 16-bit monster ID.
 assert put(0x177380,'uxth r4,r4\nb 0x177200')<=0x177400
 # Resolve cached base cells for all registered reference hunts. A
 # matching quest AND input cell are required. Preserve special aliases.
 put(0x176b2c,'b 0x177400','str r1,[r4,#12]')
 assert put(0x177400,relative('ip',0x177400,SCREEN)+"""
 ldr ip,[ip]
 cmp ip,#0
 beq done
 """+relative('ip',0x177418,PORTRAITS)+"""
 seek:
 ldrh r2,[ip]
 cmp r2,#0
 beq done
 cmp r2,r0
 addne ip,ip,#8
 bne seek
 ldrb r2,[ip,#3]
 cmp r2,r1
 ldrbeq r1,[ip,#4]
 done:
 str r1,[r4,#12]
 b 0x176b30
 """)<=PORTRAITS

def module():
 assert hashlib.sha256(core).hexdigest()=='bbb5f9e9650e97493b9df17cc9067496cd5c206d9c838c79efaca8b3ca042c04'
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
 green_code(put);results_code(put)
 for j in range(3):
  start,va,n=struct.unpack_from('<III',data,16+j*16)
  p=160+j*32
  if any(data[p:p+32]):
   assert core[p:p+32]==hashlib.sha256(core[start:start+n]).digest()
   data[p:p+32]=hashlib.sha256(data[start:start+n]).digest()
 assert len(data)==len(core)
 return bytes(data)
