from mod import *
from runtime import asm
import expansion
from hashlib import sha256

qid=11160
def gate():
 d=next(d for k,t,d in read(g('loc/arc/village/common.arc'))[1] if k.endswith('quest_group'))
 ids=[q for q,i,x,y in it('<IBBB',d[8:]) if i in (0,21) and 11000<=q<12000 and g(ext(q))[18]==14]
 assert len(ids)==73 and qid not in ids
 return pk('<74H',*ids,0)
def make():
 out=bytearray(b)
 def setat(p,old,new):
  assert len(old)==len(new) and out[256+p:256+p+len(new)]==old,hex(p)
  out[p+256:p+256+len(new)]=new
 def op(p,old,new):setat(p,asm(p,old),asm(p,new))
 def free(p,s,trail=b''):
  x=asm(p,s)+trail;setat(p,bytes(len(x)),x);return len(x)
 op(0x17a004,'mov r3,#37','mov r3,#39')
 setat(0x17a086,bytes(4),pk('<HH',qid,11161))
 op(0x1538f4,'mov r1,#216','mov r1,#218')
 op(0x181f98,'b #0x183e20','b #0x177a70')
 old='cmp r1,#53; moveq r1,#99; beq #0x17ab24; b #0x17cb00'
 free(0x177a70,old)
 setat(0x183e20,asm(0x183e20,old)+bytes(12),pk('<6I',qid,11431,254,11161,11431,510)+bytes(4))
 op(0x182a44,'bne #0x17ab04','b #0x177a80')
 free(0x177a80,'beq #0x182a48; cmp r2,#60; cmpne r2,#61; bne #0x17ab04; mov r1,#97; b #0x182a4c')
 op(0x12cc,'bl #0x183280','bl #0x177e50')
 free(0x177e50,"""
  ldr r1,[r0,#8]
  movw r2,#11160
  cmp r1,r2
  addne r2,r2,#1
  cmpne r1,r2
  bne #0x183280
  push {r4,r5,r6,lr}
  ldr r4,[r0,#4]
  adr r5,entries
  b #0x181414
 entries:
 """,gate())
 for i,(x,y) in enumerate([(2,0),(3,7),(1,0),(2,1),(2,5)]):
  pc=0x182000+32*i;new=0x177b00+32*i
  orig=f'movw r{x},#11251';op(pc,orig,f'b #{new}')
  alias=f'movweq r{y},#11150' if i!=4 else 'beq #0x182090'
  free(new,f'movw r{x},#11160;cmp r{y},r{x};addne r{x},r{x},#1;cmpne r{y},r{x};{alias};{orig};b #{pc+4}')
 op(0x28c,'bl #0x183e50','bl #0x178890')
 free(0x178890,"""
   ldrh r1,[r0,#4]
   cmp r1,#92
   bne #0x183e50
   push {r4,lr}
   mov r4,r0
   bl #0x108c0
   movw r1,#11160
   sub r2,r0,r1
   cmp r2,#1
   mov r0,r4
   pop {r4,lr}
   bhi #0x183e50
   movw r1,#0xc5c
   add r1,r1,r2,lsl #8
   strh r1,[r0,#4]
   mov r0,#0
   bx lr
 """)
 op(0x10908,'b #0x17a900','b #0x177be0')
 free(0x177be0,'movw r2,#11160;cmp r0,r2;addne r2,r2,#1;cmpne r0,r2;movweq r0,#11150;b #0x17a900')
 op(0x17fc00,'b #0x176440','b #0x1784c0')
 free(0x1784c0,'''
   ldrh r1,[r0,#4]
   movw r3,#0xc5c
   cmp r1,r3
   movweq r2,#298
   beq #0x17fc48
   add r3,r3,#256
   cmp r1,r3
   movweq r2,#299
   beq #0x17fc48
   cmp r1,#92
   bne #0x176440
   push {r0,r1,r4,lr}
   ldr r0,[r0,#28]
   bl #0x176480
   cmp r0,#0x5b
   cmpne r0,#0x55
   pop {r0,r1,r4,lr}
   beq #0x176440
   push {r0,lr}
   bl #0x108c0
   movw r2,#11160
   sub r2,r0,r2
   cmp r2,#1
   pop {r0,lr}
   bhi #0x176440
   movw r3,#298
   add r2,r2,r3
   b #0x17fc48
 ''')
 op(0x17fcac,'b #0x176500','b #0x178900')
 free(0x178900,"""
  uxth r1,r1
  movw r3,#0xc5c
  cmp r1,r3
  moveq r0,#216
  bxeq lr
  add r3,r3,#256
  cmp r1,r3
  moveq r0,#245
  bxeq lr
  cmp r1,#92
  bne #0x176500
  push {r0,r1,r4,lr}
  mov r0,lr
  bl #0x176480
  cmp r0,#0x38
  cmpne r0,#0x3c
  beq result
  cmp r0,#0x65
  bne other
  bl #0x108c0
  b match
 result:
  bl #0x177200
 match:
  movw r1,#11160
  sub r2,r0,r1
  cmp r2,#1
  bhi other
  pop {r0,r1,r4,lr}
  movlo r0,#216
  moveq r0,#245
  bx lr
 other:
  pop {r0,r1,r4,lr}
  b #0x176500
 """)
 op(0x7ba4,'bl #0x1765a0','bl #0x1794a0')
 free(0x1794a0,"""
  ldr r1,[r0,#12]
  cmp r1,#197
  moveq r1,#196
  streq r1,[r0,#12]
  beq #0x1c0e0
  cmp r1,#245
  moveq r1,#197
  streq r1,[r0,#12]
  beq #0x1c0e0
  cmp r1,#216
  beq #0x1c0e0
  cmp r1,#219
  bne #0x1765a0
  push {r4,lr}
  mov r4,r0
  ldr r0,[r4,#28]
  bl #0x176480
  cmp r0,#0x38
  cmpne r0,#0x3c
  beq size_result
  cmp r0,#0x65
  bne original
  ldr r2,[r4,#0x48]
  cmp r2,#0
  beq original
  ldr r3,[r2]
  cmp r3,#2
  ldreq r3,[r2,#4]
  cmpeq r3,#7
  bne original
  bl #0x108c0
  b check_result
 size_result:
  bl #0x177200
 check_result:
  movw r1,#11160
  sub r0,r0,r1
  cmp r0,#1
  bhi original
  movlo r1,#216
  moveq r1,#197
  str r1,[r4,#12]
  mov r0,r4
  pop {r4,lr}
  b #0x1c0e0
 original:
  mov r0,r4
  pop {r4,lr}
  b #0x1765a0
 """)
 setat(0x177740,bytes(24),pk('<H3B3x',qid,170,219,216)+pk('<H3B3x',11161,170,219,245)+bytes(8))
 # Read a private ground section on Jhen hunts only.
 op(0x1696cc,'bl #0xfa08','bl #0x178650')
 free(0x178650,'''push {r0,r1,r2,r3,r4,lr}
  bl #0x108c0
  movw r1,#11160
  sub r0,r0,r1
  cmp r0,#1
  pop {r0,r1,r2,r3,r4,lr}
  movlo r2,#1
  moveq r2,#2
  b #0xfa08''')
 # Run PreWater's stage alias first, changing just the art archives.
 op(0x17a45c,'mov r0,r5','b #0x1786a0')
 free(0x1786a0,'''cmp r6,#56
  cmpne r6,#58
  bne done
  ldr r0,[r4,#12]
  cmp r0,#33
  bne done
  bl #0x108c0
  movw r1,#11161
  cmp r0,r1
  moveq r1,#43
  streq r1,[r4,#12]
 done:
  mov r0,r5
  b #0x17a460''')
 from routing import extend
 extend(op,free)
 from dusk import route
 route(op,free)
 from sand import route as sand_route
 sand_route(op,free)
 from logbook import install
 install(op,free)
 expansion.extend(op,free,setat)
 from loot import rewards
 rewards(op,free,setat)
 assert b[0x184100:]==out[0x184100:]
 out[160:192]=sha256(out[256:0x184100]).digest()
 return out
if __name__=='__main__':
 path=P('Patch/exefs');path.mkdir(parents=True,exist_ok=True)
 (path/'subsdk1').write_bytes(make())

 (path/expansion.IPS).write_bytes(expansion.ips())
