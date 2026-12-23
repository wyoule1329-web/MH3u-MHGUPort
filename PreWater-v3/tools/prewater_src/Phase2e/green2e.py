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

def module():
 # Only apply to the verified PreWater 2d module. All locations are module RVAs.
 assert hashlib.sha256(core).hexdigest()==files[CORE][3]
 data=bytearray(core)
 def patch(at,src,old=None):
  code=asm(at,src)
  expected=asm(at,old) if old else bytes(len(code))
  assert len(code)==len(expected) and data[256+at:256+at+len(code)]==expected,hex(at)
  data[256+at:256+at+len(code)]=code
  return at+len(code)
 # The existing quest, actor, family and live-record checks come before
 # this test. Keep 7/1's stock-first release and remove the phase-2 slam path.
 assert core[256+0x176e90:256+0x176e98]==asm(0x176e90,'cmp r9,#1; beq 0x176edc')
 patch(0x176e98,'b 0x178d80','cmp r9,#8')
 # r4 = owner, r7 = record, r6 = Green's state. +24 is nonzero only
 # during this synchronous emission. +20/+28 are spare in the 32-byte state.
 # Take one XZ sample for the whole fan. No per-frame homing. Use the
 # game's selected hunter, including its sub and param, never player 0.
 # Target layout follows Definitive em007_01_mv_b.c and em057_01_shell046.c.
 patch(0x177814,'b 0x177900','bl 0x180b60')
 assert patch(0x177900,f"""
 {relative('r3',0x177900,0x1b1000)}
 push {{r2,lr}}
 {imm('r0',0x7fc00000)}
 str r0,[r6,#20]
 ldrb r0,[r7,#0x230]
 cmp r0,#6
 addeq r0,r7,#0x1d0
 beq sample
 cmp r0,#1
 bne send
 ldr r3,[r3]
 {imm('ip',0xc2eb4)}
 add ip,r3,ip
 mov r0,r4
 ldrb r1,[r7,#0x232]
 ldrb r2,[r7,#0x234]
 blx ip
 cmp r0,#0x10000
 blo send
 cmn r0,#0x10000
 bhs send
 tst r0,#3
 bne send
 add r0,r0,#0x40
 sample:
 ldr r1,[r0]
 ldr r3,[r0,#8]
 str r1,[r6,#20]
 str r3,[r6,#28]
 send:
 pop {{r2,lr}}
 bl 0x180b60
 mov r0,#0
 str r0,[r6,#20]
 str r0,[r6,#28]
 b 0x177818
 """)<=0x177a00
 # At the original correction site, live shell, param pointer and owner
 # have already been checked. Keep joint 143 for origin and height.
 # Target minus origin supplies the centre angle to the existing atan2.
 # Lucent, invalid/absent targets and nearly coincident points retain the
 # 2d tail vector and its facing fallback. No enemy rotation is written.
 patch(0x1762fc,'b 0x177a00','vldr s0,[sp]')
 assert patch(0x177a00,f"""
 {relative('r2',0x177a00,GSTATE)}
 ldr r0,[r2,#24]
 cmp r0,r4
 bne prior
 vldr s0,[r2,#20]
 vldr s1,[r2,#28]
 vldr s2,[sp]
 vldr s3,[sp,#8]
 vsub.f32 s0,s0,s2
 vsub.f32 s1,s1,s3
 vmul.f32 s4,s0,s0
 vmla.f32 s4,s1,s1
 vmov r0,s4
 {imm('r1',f32(12000.0**2))}
 cmp r0,r1
 bhi prior
 {imm('r1',f32(32.0**2))}
 cmp r0,r1
 blo prior
 b 0x176340
 prior:
 vldr s0,[sp]
 b 0x176300
 """)<=0x177b00
 for j in range(3):
  start,va,n=struct.unpack_from('<III',data,16+j*16);p=160+32*j
  if any(data[p:p+32]):
   assert core[p:p+32]==hashlib.sha256(core[start:start+n]).digest()
   data[p:p+32]=hashlib.sha256(data[start:start+n]).digest()
 return bytes(data)
