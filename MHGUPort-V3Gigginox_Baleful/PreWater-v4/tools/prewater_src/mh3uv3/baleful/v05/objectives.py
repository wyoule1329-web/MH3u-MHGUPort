"""Exercise the add-on in a synthetic ARM environment, with no game running."""
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
from pathlib import Path
from hashlib import sha256
import struct
from arm import assemble as asm, NS
def U(b):return struct.unpack_from('<I',b,0)[0]
base=0x100000;main=0x600000; mem=0x400000;fr=mem+0x2000;sp=mem+0x8000
def cpu(d):
 c=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 c.mem_map(base,0x300000);c.mem_map(mem,0x100000);c.mem_map(main,0x1900000)
 for i in range(3):
  off,va,sz=struct.unpack_from('<3I',d,16+i*16);seg=d[off:off+sz]
  assert sha256(seg).digest()==d[160+32*i:192+32*i]
  c.mem_write(base+va,seg)
 c.reg_write(UC_ARM_REG_SP,sp);c.reg_write(UC_ARM_REG_R0,fr)
 return c
def u(c,a):return U(c.mem_read(a,4))
def w(c,a,v):c.mem_write(a,struct.pack('<I',v))
def stop(c,entry,exits):
 seen=[]
 def watch(cpu,addr,sz,extra):
  if addr in exits:
   seen.append(addr);cpu.emu_stop()
 hook=c.hook_add(UC_HOOK_CODE,watch)
 c.emu_start(entry,0,count=60000)
 c.hook_del(hook)
 assert seen,hex(c.reg_read(UC_ARM_REG_PC))
 return seen[-1]
def init(ns):
    c=cpu(ns)
    c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    c.mem_write(main+0x4971c,asm(0,"mov r0,#0;bx lr"))
    w(c,base+0x1bd454,base+0x1b1000)
    w(c,base+0x1b1000,main)
    w(c,main+0x188ad90,mem+0xa000)
    w(c,main+0x188ae38,mem+0xb000)
    c.mem_write(base+0xec2c,asm(0,'bx lr'))
    return c
def quest(c,q,posted=0):
    w(c,mem+0xa000+0xe0,q)
    w(c,mem+0xb000+0xd68,posted)
def call(c,addr,ret=mem+0x4500,r1=0,r0=fr,until=None):
    c.reg_write(UC_ARM_REG_R0,r0)
    c.reg_write(UC_ARM_REG_R1,r1)
    c.reg_write(UC_ARM_REG_LR,ret)
    stop(c,base+addr,[ret if until is None else base+until])
    assert c.reg_read(UC_ARM_REG_SP)==sp
    return c.reg_read(UC_ARM_REG_R0)
def exercise(d):
 from math import sin,cos,isclose
 from itertools import product
 def fp(x):return struct.unpack('<I',struct.pack('<f',x))[0]
 def fval(n):return struct.unpack('<f',struct.pack('<I',n))[0]
 def hook(c,ip,callback):
  def run(cpu,addr,sz,extra):
   callback(cpu)
   cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
  return c.hook_add(UC_HOOK_CODE,run,begin=ip,end=ip)
 q=mem+0x31000
 self=mem+0x12000;rec=mem+0x24000
 c=init(d)
 c.mem_write(main+0x50b64,asm(0,'cmp r0,#3;moveq r0,#2;movne r0,#255;bx lr'))
 def tally(qid,dead,kind,target,flags=9,phase=1):
  c.mem_write(q,bytes(384))
  w(c,q+0xe0,qid);w(c,q+0xec,flags);w(c,q+0xf0,target|(1<<16));w(c,q+0x50,phase)
  w(c,fr+16,dead);w(c,fr+20,q);w(c,fr+92,kind);w(c,fr,0xffffffff if dead!=3 else 2)
  before=bytes(c.mem_read(q,384))
  call(c,0x175e00,until=0xe3ac)
  allowed=(3,3075 if qid==11162 else 3331)
  matched=(qid in (11162,11163) and dead in allowed and kind in(0,1)and target in allowed and flags==9 and phase==1)
  if matched:
   assert u(c,fr)==2 and (u(c,q+0xf0)&65535)==dead
  else:assert bytes(c.mem_read(q,384))==before
  # Simulate the original failure: the host did not set the done flag.
  call(c,0x175f00,until=0xa0350)
  assert u(c,q+0xec)==(flags|32 if matched else flags),(qid,dead,kind,target,flags,phase)
  after=bytes(c.mem_read(q,384))
  if matched:
   assert after[:0xec]==before[:0xec] and after[0xf2:]==before[0xf2:]
  else:assert after==before
  call(c,0x175f00,until=0xa0350)
  assert after==bytes(c.mem_read(q,384))
 cases=list(product([11162,11163,11208,11159],[3,3075,3331,259,0x102c,67],[0,1,2],[3,3075,3331,67],[9,0x29,0x49,0x89,0x208],[1,4]))
 for case in cases:tally(*case)
 print('PASS',len(cases),'ARM objective cases including slay, capture, repeat credit, end states, failure, Giggi, unrelated targets and other quests.')
 for qid in [11162,11163,11159,11208]:
  quest(c,qid)
  w(c,fr+4,3)
  if qid in (11162,11163):assert call(c,0x176b40)==1 and u(c,fr)==(302 if qid==11163 else 300)
  else:call(c,0x176b40,until=0x179000)
 print('PASS Quest-scoped name lookup for native ID 3, including the in-hunt quest menu.')
 c=init(d);c.mem_map(main+0x2127000,4096)
 w(c,fr,self);w(c,self+0x1428,rec);w(c,self+0xb624,mem+0x38000);w(c,self+0xb628,mem+0x39000)
if __name__=="__main__":exercise(Path("Patch/exefs/subsdk1").read_bytes())
