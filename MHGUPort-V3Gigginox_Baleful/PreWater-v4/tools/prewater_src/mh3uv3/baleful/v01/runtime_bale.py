"""Append Baleful to the exact v20 PreWater module. Keep the G2 gate and all previous IDs."""
from arm import assemble as asm
from paths4 import *
Q=11163
ID=0xd03
CELL=232
def module():
 out=bytearray((src/ns).read_bytes())
 assert hx(out)=='e8c74fd8a50e86ab88ee6bd7aa5549a7fbadd24681be7410285e98222ceb9809'
 assert out[160:192]==hashlib.sha256(out[256:0x184100]).digest()
 def patch(p,b,c):
  assert len(b)==len(c) and out[p+256:p+256+len(c)]==b,(hex(p),b.hex(),out[p+256:p+256+len(c)].hex())
  out[p+256:p+256+len(c)]=c
 def op(p,a,b):patch(p,asm(p,a),asm(p,b))
 pos=0x172940
 def redirect(p,old,body,cond=''):
  nonlocal pos
  code=asm(pos,body)
  assert pos+len(code)<=0x173800
  patch(pos,bytes(len(code)),code)
  op(p,old,f'b{cond} #{pos}')
  pos+=len(code)
 # Table grows across the first two instructions of an existing lookup.
 # Move that entry, leave the rest at its original PC.
 redirect(0x178898,'bne #0x183e50','ldrh r1,[r0,#4];cmp r1,#12;b #0x183e58','ne')
 patch(0x183e44,bytes(12)+asm(0x183e50,'ldrh r1,[r0,#4];cmp r1,#12'),pack('<5I',Q,11208,510,0,0))
 op(0x1538f4,'mov r1,#219','mov r1,#220')
 op(0x17a004,'mov r3,#40','mov r3,#41')
 patch(0x17a08c,bytes(2),pack('<H',Q))
 redirect(0x177f24,'cmp r2,#62','cmp r2,#62; cmpne r2,#63; b #0x177f28')
 # Expand equality tests locally. Save the scratch constant and respect
 # the previous test for the native proxy in conditional instructions.
 def pair(p,a,b,step=1,cond=''):
  old=f'cmp{cond} {a},{b}'
  redirect(p,old,f'{old}; push {{{b}}}; addne {b},{b},#{step};cmpne {a},{b};pop {{{b}}};b #{p+4}')
 for p,a,b in [(0x177f48,1,2),(0x176644,0,2),(0x176664,7,3),(0x176684,0,1),
     (0x1766a4,1,2),(0x1766c4,5,2),(0x1766e4,0,2),(0x176708,7,3),
     (0x175b54,0,1),(0x172130,0,1),(0x178ef8,0,1),
     (0x175e14,2,3),(0x175f14,2,3),(0x178748,0,1)]:pair(p,f'r{a}',f'r{b}')
 for p,a,b in [(0x175b3c,1,2),(0x172120,1,2),(0x178ee8,1,2),
     (0x17870c,1,2)]:pair(p,f'r{a}',f'r{b}',256,'ne')
 # The native ID is shared. Only the matching private species ID
 # may count as an alternative in the two individual objectives.
 for p,a,b in [(0x175e34,2,3),(0x175e48,3,12),(0x175f34,2,3),(0x175f48,3,12)]:
  redirect(p,f'cmpne r{a},r{b}', f"""
    beq #{p+4}
    push {{r0,r1,r{b}}}
    ldr r0,[r1,#0xe0]
    movw r1,#11163
    cmp r0,r1
    addeq r{b},r{b},#256
    cmp r{a},r{b}
    pop {{r0,r1,r{b}}}
    b #{p+4}""")
 pair(0x176788,'r1','r3',256)
 redirect(0x17673c,'cmp r0,r1',f'''
  cmp r0,r1
  beq #0x176740
  add r1,r1,#1
  cmp r0,r1
  bne #0x176740
  mov r0,r4
  pop {{r4,lr}}
  movw r1,#{ID}
  b #0x176750''')
 # The post-sweep controller and the older egg particle path are both
 # exclusive to regular Gigginox. No egg reserve, activation or spawn.
 redirect(0x1724e0,'b #0x170000',f'''
   push {{r0-r3,ip,lr}}
   bl #0x108c0
   movw r1,#{Q}
   cmp r0,r1
   pop {{r0-r3,ip,lr}}
   beq #0x175d7c
   b #0x170000''')
 # Counter override and Hunter's Notes. End markers stay in place after
 # the extended lists. Hunter's Notes indices are zero-based.
 end=pack('<4I',0,0xffffffff,0,0)
 patch(0x1801d0,end+bytes(16),pack('<IHBBHHBBBB',302,ID,11,5,267,65535,3,1,1,0)+end)
 op(0x17fa24,'mov r3,#56','mov r3,#60')
 op(0x17fa44,'cmp r3,#169','cmp r3,#170')
 op(0x17fbbc,'cmp r1,#169','cmp r1,#170')
 patch(0x176ca8,bytes(12),pack('<3H',Q,3,ID)+bytes(6))
 patch(0x177758,bytes(16),pack('<H3B3x',Q,6,6,247)+bytes(8))
 # Original resolver returns 1 for normal, 0 for unrelated. Add 2 for
 # Baleful, both by distinct private ID and live or latched quest ID.
 redirect(0x17746c,'cmp r4,r6','cmp r4,r6;beq #0x1774c8; add r6,r6,#256;cmp r4,r6;moveq r0,#2;popeq {r4,r5,r6,pc};b #0x177474')
 redirect(0x1774c0,'cmp r0,r1','cmp r0,r1; beq #0x1774c8;add r1,r1,#1;cmp r0,r1;moveq r0,#2;popeq {r4,r5,r6,pc};b #0x1774d0')
 redirect(0x177510,'cmp r0,#1','cmp r0,#2; bne other; pop {r0,r1,r2,lr}; movw r2,#302; b #0x17fc48; other: cmp r0,#1;b #0x177514')
 redirect(0x17754c,'cmp r0,#1','cmp r0,#2; bne other; pop {r0,r1,r2,lr}; mov r0,#247; bx lr; other: cmp r0,#1;b #0x177550')
 redirect(0x176b5c,'cmp r0,r2','cmp r0,r2; beq #0x176b60; add r2,r2,#1;cmp r0,r2; bne #0x176b60;mov r0,r4;pop {r4,lr}; movw r2,#302;b #0x17fc48')
 redirect(0x178104,'cmp r1,#246',f'cmp r1,#247;moveq r1,#{CELL};beq #0x178180;cmp r1,#246;b #0x178108')
 redirect(0x17816c,'cmp r0,#1',f'cmp r0,#2;bne other;mov r0,r4;pop {{r4,lr}};mov r1,#{CELL};b #0x178180;other: cmp r0,#1;b #0x178170')
 # Private capture and wound rewards. The previous branch for regular
 # Gigginox is unchanged. Add a matching set of forge history bits.
 from materials import reward
 patch(0x173000,bytes(468),reward())
 redirect(0x178748+4,'mov r0,r4',"""
    bne other
    movw r1,#11163
    cmp r0,r1
    bne reg
    mov r0,r4
    pop {r4,lr}
    adr r2,here
    ldr r1,here
    sub r2,r2,r1
    str r2,[r0]
    mov r0,#1
    bx lr
 here:
    .word 0x12345678
 reg:
    mov r0,r4
    pop {r4,lr}
    b #0x178780
 other:
    cmp r0,r1
    mov r0,r4
    b #0x178750""")
 at=out.index(pack('<I',0x12345678),256+0x172940,256+pos)
 wr('<I',out,at,(at-256-0x173000)&0xffffffff)
 # 4 bits per recipe. Both armor styles, and one listing for each of
 # the four selected weapons, with no extra unlocks elsewhere.
 redirect(0x1798a4,'cmp r1,#5',"""
    cmp ip,#4
    bne original
    cmp r1,#5
    bls #0x1798b8
    cmp r1,#13
    cmpne r1,#14
    cmpne r1,#18
    cmpne r1,#19
    beq #0x1798b8
 original:
    cmp ip,#5
    bne fallback
    cmp r1,#5
    bls #0x1798b8
 fallback:
    cmp r1,#5
    b #0x1798a8""")
 for pc in [0x14448,0x144dc]:op(pc,'movw r3,#3309','movw r3,#3314')
 op(0x14578,'movw r1,#3310','movw r1,#3315')
 # Extra lightning windows for the two former hatches. Continue through
 # v18's serial / hit-stop and hit cancellation logic, using the new
 # private HDE 65 and the floor attachment of volume 20.
 patch(0x173250,bytes(24),b''.join(pack('<12B',slot,fire,fire+30,255,255,65,20,20,60,60,2,2)for slot,fire in [(12,160),(1,144)]))
 redirect(0x172354,'lsr r0,r8,#8',"""
    movw r1,#0x20c
    cmp r8,r1
    movwne r1,#0x401
    cmpne r8,r1
    bne usual
    bl #0x108c0
    movw r1,#11163
    cmp r0,r1
    bne usual
    adr r7,here
    ldr r0,here
    add r7,r7,r0
    cmp r8,#0x400
    addhi r7,r7,#12
    b #0x172380
 here:
    .word 0x1234bb11
 usual:
    lsr r0,r8,#8
    b #0x172358""")
 def literal(mark,goal):
  off=out.index(pack('<I',mark),256+0x172940,256+pos)
  wr('<I',out,off,(goal-(off-256))&0xffffffff)
 literal(0x1234bb11,0x173250)
 # Bound frame conversion to [0,256) for the longer sac animations.
 redirect(0x1723cc,'cmp r1,#0x43000000','movw r0,#0;movt r0,#0x4380;cmp r1,r0;b #0x1723d0')
 # em052 and em004 have matching physical values, reversed fire and
 # water weaknesses. Keep the private table on both sides of rage.
 hz=bytearray(out[256+0x178f40:256+0x178f88])
 for i in range(3):
  for j in (2,12):
   o=i*24+j+3;hz[o],hz[o+1]=hz[o+1],hz[o]
 patch(0x173200,bytes(len(hz)),hz)
 redirect(0x180f84,'mov r10,#3',"""
    bl #0x108c0
    movw r1,#11163
    cmp r0,r1
    adreq r8,ref
    ldreq r0,ref
    addeq r8,r8,r0
    mov r10,#3
    b #0x180f88
 ref:
    .word 0x1234bb12""")
 literal(0x1234bb12,0x173200)
 assert pos<=0x173000
 print('Module extension ends at',hex(pos))
 out[160:192]=hashlib.sha256(out[256:0x184100]).digest()
 emit(ns,out)
def bounds():
 target=next((src/'exefs').glob('*.ips'))
 d=bytearray(target.read_bytes())
 assert hx(d)=='4e88bce162d399d8bc5d2eea218fef7c50008330c5196e984b2a72de26d81a69'
 from expansion import limit
 remaining=set(limit)
 sites={0x55ff3c,0x5246bc,0x524750,0x55ff84,0x5b0cb8}
 p=5
 while d[p:p+4]!=b'EEOF':
  a,n=up('>IH',d,p);p+=6
  if a-256 in remaining:
   remaining.remove(a-256)
   val=up('<I',d,p)[0]
   assert n==4 and val&4095==limit[a-256]+19
   wr('<I',d,p,val+5)
  if a-256 in sites:
   sites.remove(a-256)
   assert n==4 and d[p]==(168 if a-256==0x55ff3c else 169)
   d[p]=170
  p+=n or 3
 assert p+4==len(d) and not sites and not remaining
 emit('exefs/'+target.name,d)
if __name__=='__main__':module();bounds()
