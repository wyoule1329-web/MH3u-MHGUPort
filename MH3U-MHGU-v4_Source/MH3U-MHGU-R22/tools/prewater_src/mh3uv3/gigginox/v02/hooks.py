from mod import *
from runtime import asm,sha256
from expansion import IPS,entries,limit,notes_sites
from drops import record
from data import db
qid=11162
def gate():
 ids=[q for q,i,x,y in it('<IBBB',P('quest_group.dat').read_bytes()[8:]) if i in (0,21) and 11000<=q<12000 and g(ext(q))[18]==12]
 assert len(ids)==43 and 11208 in ids
 return pk('<44H',*ids,0)
def bits():
 offsets=[0]*22
 for i in (*range(1,6),8,10,13,14,18,19):
  k=f'armorCreateA{i-1:02}' if i<6 else f'weaponCreateW{i-7:02}'
  ix,n,*_=db['table\\'+k][-1]
  offsets[i]=4*(ix+n)
 return offsets
def ips():
 d=bytearray(P('base',IPS).read_bytes());left=set(limit)|notes_sites
 for pc,p,buf in entries(bytes(d)):
  if pc not in left:continue
  left.remove(pc)
  val=up('<I',buf)[0]
  if pc in notes_sites:
   assert val&255==168
   # One past the last complete pair, rounded down, for the two-at-a-time path.
   if pc!=0x55ff3c:val+=1
  else:
   assert val&4095==limit[pc]+12
   val+=7
  d[p:p+4]=pk('<I',val)
 assert not left
 return d
def make():
 out=bytearray(b)
 def patch(p,old,new):
  assert len(old)==len(new) and out[256+p:256+p+len(new)]==old,hex(p)
  out[p+256:p+256+len(new)]=new
 def op(p,old,new):patch(p,asm(p,old),asm(p,new))
 def free(p,s,trail=b''):
  x=asm(p,s)+trail;patch(p,bytes(len(x)),x)
  print(hex(p),hex(p+len(x)))
 op(0x17a004,'mov r3,#39','mov r3,#40')
 patch(0x17a08a,bytes(2),pk('<H',qid))
 op(0x1538f4,'mov r1,#218','mov r1,#219')
 patch(0x183e38,bytes(16),pk('<4I',qid,11208,254,0))
 op(0x177a8c,'bne #0x17ab04','b #0x177f20')
 free(0x177f20,'beq #0x177a90; cmp r2,#62; bne #0x17ab04; mov r1,#99; b #0x182a4c')
 op(0x12cc,'bl #0x177e50','bl #0x177f40')
 free(0x177f40,'''
  ldr r1,[r0,#8]
  movw r2,#11162
  cmp r1,r2
  bne #0x177e50
  push {r4,r5,r6,lr}
  ldr r4,[r0,#4]
  adr r5,entries
  b #0x181414
 entries:
 ''',gate())
 # Use the complete Thin Ice map alias, without substituting its actual quest record.
 for i,(x,y) in enumerate([(2,0),(3,7),(1,0),(2,1),(2,5)]):
  pc=0x182000+32*i;orig=0x177b00+32*i;dest=0x176640+32*i
  op(pc,f'b #{orig}',f'b #{dest}')
  replace=f'movweq r{y},#11159' if i!=4 else 'beq #0x17c010'
  free(dest,f'movw r{x},#11162;cmp r{y},r{x};{replace};b #{orig}')
 op(0x10908,'b #0x177be0','b #0x1766e0')
 free(0x1766e0,'movw r2,#11162;cmp r0,r2;movweq r0,#11159;b #0x177be0')
 # The Tundra label path re-reads the original quest ID in 178600.
 op(0x178600,'ldr r7,[r1,#8]','b #0x176700')
 free(0x176700,'ldr r7,[r1,#8];movw r3,#11162;cmp r7,r3;movweq r7,#11159;b #0x178604')
 op(0x28c,'bl #0x178890','bl #0x176720')
 free(0x176720,'''
   ldrh r1,[r0,#4]
   cmp r1,#3
   bne #0x178890
   push {r4,lr}
   mov r4,r0
   bl #0x108c0
   movw r1,#11162
   cmp r0,r1
   mov r0,r4
   pop {r4,lr}
   bne #0x178890
   movw r1,#0xc03
   strh r1,[r0,#4]
   mov r0,#0
   bx lr
 ''')
 for pc in (0x14448,0x144dc):op(pc,'movw r3,#3302','movw r3,#3309')
 op(0x14578,'movw r1,#3303','movw r1,#3310')
 end=pk('<4I',0,0xffffffff,0,0)
 patch(0x1801c0,end+bytes(16),pk('<IHBBHHBBBB',300,0xc03,11,5,266,65535,3,1,1,0)+end)
 op(0x17fa24,'mov r3,#52','mov r3,#56')
 op(0x17fa44,'cmp r3,#168','cmp r3,#169')
 op(0x17fbbc,'cmp r1,#168','cmp r1,#169')
 patch(0x176ca2,bytes(12),pk('<3H',qid,3,0xc03)+bytes(6))
 op(0x17fe80,'b #0x178480','b #0x176780')
 free(0x176780,'ldrh r1,[r0,#4];movw r3,#0xc03;cmp r1,r3;moveq r1,#3;strheq r1,[r0,#4];b #0x178480')
 # Return 1 only on this hunt in HUD/results or with its private ID.
 free(0x177460,'''
  push {r4,r5,r6,lr}
  uxth r4,r1
  movw r6,#0xc03
  cmp r4,r6
  beq yes
  bl #0x176480
  cmp r0,#0x38
  cmpne r0,#0x3c
  beq result
  cmp r0,#0x65
  beq hunt
  adr r5,scene
  ldr r6,[r5]
  ldr r6,[r5,r6]
  cmp r6,#0
  beq no
 result:
  bl #0x177200
  b check
 hunt:
  cmp r4,#3
  movwne r6,#65535
  cmpne r4,r6
  bne no
  bl #0x108c0
 check:
  movw r1,#11162
  cmp r0,r1
  bne no
 yes:
  mov r0,#1
  pop {r4,r5,r6,pc}
 no:
  mov r0,#0
  pop {r4,r5,r6,pc}
 scene:
 ''',pk('<I',0x2504e0-0x1774d8))
 op(0x17fc00,'b #0x179d80','b #0x177500')
 free(0x177500,'''
  push {r0,r1,r2,lr}
  ldrh r1,[r0,#4]
  ldr r0,[r0,#28]
  bl #0x177460
  cmp r0,#1
  pop {r0,r1,r2,lr}
  bne #0x179d80
  movw r2,#300
  b #0x17fc48
 ''')
 op(0x17fcac,'b #0x179dc0','b #0x177540')
 free(0x177540,'''
  push {r0,r1,r2,lr}
  mov r0,lr
  bl #0x177460
  cmp r0,#1
  pop {r0,r1,r2,lr}
  bne #0x179dc0
  mov r0,#246
  bx lr
 ''')
 op(0x7ba4,'bl #0x179e00','bl #0x178100')
 free(0x178100,'''
   ldr r1,[r0,#12]
   cmp r1,#246
   beq giggi
   cmp r1,#237
   moveq r1,#233
   streq r1,[r0,#12]
   beq #0x1c0e0
   push {r4,lr}
   mov r4,r0
   ldr r0,[r4,#28]
   bl #0x176480
   cmp r0,#0x65
   bne query
   ldr r2,[r4,#0x48]
   cmp r2,#0
   beq other
   ldr r3,[r2]
   cmp r3,#2
   ldreq r3,[r2,#4]
   cmpeq r3,#7
   bne other
   ldr r1,[r4,#12]
   cmp r1,#6
   bne other
 query:
   ldr r0,[r4,#28]
   mvn r1,#0
   bl #0x177460
   cmp r0,#1
   bne other
   mov r0,r4
   pop {r4,lr}
 giggi:
   mov r1,#237
   str r1,[r0,#12]
   b #0x1c0e0
 other:
   mov r0,r4
   pop {r4,lr}
   b #0x179e00
 ''')
 patch(0x177750,bytes(16),pk('<H3B3x',qid,6,6,246)+bytes(8))
 # Reserve a new result table and a separate G-rank dispatch.
 patch(0x17bde0,bytes(468),record())
 op(0x180820,'b #0x177d40','b #0x178700')
 free(0x178700,'''
   ldrh r1,[r0,#4]
   cmp r1,#3
   movwne r2,#0xc03
   cmpne r1,r2
   bne #0x177d40
   ldr r2,[r0]
   cmp r2,#0
   beq #0x177d40
   ldr r2,[r2,#0xa4]
   cmp r2,#0
   beq #0x177d40
   ldrb r2,[r2,#44]
   cmp r2,#4
   bne #0x177d40
   push {r4,lr}
   mov r4,r0
   bl #0x108c0
   movw r1,#11162
   cmp r0,r1
   mov r0,r4
   pop {r4,lr}
   bne #0x177d40
   b #0x178780
 ''')
 free(0x178780,f'movw r2,#{0x17bde0-0x178790};movt r2,#0;add r2,pc,r2;str r2,[r0];mov r0,#1;bx lr')
 op(0x788c,'bl #0x178260','bl #0x179880')
 free(0x179880,'''
  ldr r1,[r0,#4]
  cmp r1,#19
  bhi #0x178260
  adr r2,first
  ldr r2,[r2,r1,lsl #2]
  cmp r2,#0
  beq #0x178260
  ldr ip,[r0,#8]
  sub ip,ip,r2
  cmp r1,#5
  cmpls ip,#1
  bls listed
  cmp ip,#0
  bne #0x178260
 listed:
  mov r1,#1
  str r1,[r0]
  mov r0,#1
  bx lr
 first:
 ''',pk('<22I',*bits()))
 assert b[0x184100:]==out[0x184100:]
 out[160:192]=sha256(out[256:0x184100]).digest()
 return out
if __name__=='__main__':
 path=P('Patch/exefs');path.mkdir(parents=True,exist_ok=True)
 (path/'subsdk1').write_bytes(make())
 (path/IPS).write_bytes(ips())
