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
  matched=(qid==11162 and dead in (3,3075)and kind in(0,1)and target in(3,3075)and flags==9 and phase==1)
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
 cases=list(product([11162,11208,11159],[3,3075,259,0x102c,67],[0,1,2],[3,3075,67],[9,0x29,0x49,0x89,0x208],[1,4]))
 for case in cases:tally(*case)
 print('PASS',len(cases),'ARM objective cases including slay, capture, repeat credit, end states, failure, Giggi, unrelated targets and other quests.')
 for qid in [11162,11159,11208]:
  quest(c,qid)
  w(c,fr+4,3)
  if qid==11162:assert call(c,0x176b40)==1 and u(c,fr)==300
  else:call(c,0x176b40,until=0x179000)
 print('PASS Quest-scoped name lookup for native ID 3, including the in-hunt quest menu.')
 c=init(d);c.mem_map(main+0x2127000,4096)
 w(c,fr,self);w(c,self+0x1428,rec);w(c,self+0xb624,mem+0x38000);w(c,self+0xb628,mem+0x39000)
 w(c,main+0x21270e0,mem+0x3a000);w(c,self+0x1054,6)
 w(c,rec+64,fp(130));w(c,rec+68,fp(18));w(c,rec+72,fp(12));w(c,rec+0x54,0)
 events=[]
 mats=mem+0x43000
 objs=[mats+0x100*k for k in range(1,7)]
 vt=mats+0x900
 w(c,self+0xf8,mats);w(c,self+0xfc,6);w(c,vt+0x18,main+0xb04c0c);w(c,rec+0x370,5000)
 for i,t in enumerate([1,3,50,6,7,8]):
  w(c,mats+4*i,objs[i]);w(c,objs[i],vt);w(c,objs[i]+8,1);w(c,objs[i]+0x18,t<<22)
 def plus(c):
  p=r(0)+8;w(c,p,u(c,p)+1)
 def minus(c):
  p=r(0)+8;w(c,p,u(c,p)-1);assert u(c,p)>0
 def swap(c):
  assert r(0)==self and r(2) in [0,1]
  p=mats+4*r(2);x,y=u(c,p),r(1)
  w(c,x+8,u(c,x+8)-1);assert u(c,x+8)>0
  w(c,p,y);w(c,y+8,u(c,y+8)+1)
 for ip,func in [(0x8172c,lambda c:ret(int(u(c,rec+0x518)==1))),(0xb04a90,plus),(0xb04c0c,minus),(0x890ae8,swap)]:hook(c,main+ip,func)
 
 def r(i):return c.reg_read(UC_ARM_REG_R0+i)
 def ret(i):c.reg_write(UC_ARM_REG_R0,i)
 def ff():return fval(c.reg_read(UC_ARM_REG_S0))
 def sf(y):c.reg_write(UC_ARM_REG_S0,fp(y))
 def mark(c):
  assert r(0)==self and r(1)==r(2)==0
  ret(int(prev<ff()<=t))
 def ground(c):
  assert r(0)==mem+0x3a000 and r(3)==6
  assert fval(u(c,r(1)+4))==318 and fval(u(c,r(2)+4))==-482
  c.mem_write(u(c,c.reg_read(UC_ARM_REG_SP)),bytes([1]));sf(16.5)
 def effect(c):
  # Capture the real v4 efx_world call at GU's final unitEfxPost boundary.
  assert r(0)==self and r(1)==mem+0x38000 and r(2)==2
  s=c.reg_read(UC_ARM_REG_SP);req=u(c,s)
  assert u(c,s+4)==mem+0x39000 and u(c,req+28)&1
  events.append((r(3),*struct.unpack('<3f',c.mem_read(req+192,12))))
  ret(0)
 for ip,func in [(0xb0a00,lambda c:ret(mot)),(0xb0a24,mark),(0x13efde8,lambda c:sf(sin(ff()))),(0x13efdf4,lambda c:sf(cos(ff()))),(0x183ad0,ground),(0x40b10,lambda c:c.mem_write(r(0),bytes(256))),(0x40b50,lambda c:None),(0x53b500,effect)]:
  hook(c,main+ip,func)
 # The mod's debug logger has no game to log to.
 c.mem_write(base+0xec2c,asm(0,'bx lr'))
 def frame(qid,actor,rage):
  quest(c,qid);w(c,self+0xb5f0,actor);w(c,rec+0x518,rage)
  call(c,0x175b20,until=0xb973c)
  assert c.reg_read(UC_ARM_REG_R0)==fr
 for mot,expect in [(0x203,[]),(0x20c,[1520,1522]),(0x21c,[1521]),(0x225,[1521]),(0x1c,[])]:
  for qid,actor in [(11162,3),(11162,3075),(11162,259),(11159,3),(11208,3)]:
   events.clear();prev=-1
   w(c,self+0x110,0x346b)
   for t in range(0,278,5):
    rage=int(20<=t<147)
    frame(qid,actor,rage)
    bits=u(c,self+0x110)
    if qid==11162 and actor in (3,3075):
     assert (bits&0x10001)==1
     assert u(c,mats+4)==objs[0 if rage else 1] and u(c,mats)==objs[1 if rage else 0]
     assert all(u(c,x+8)==1 for x in objs)
     assert bits&0x294a==0x842,hex(bits)
    else:assert bits==0x346b and u(c,mats+4)==objs[1]
    prev=t
   assert [x[0]for x in events]==(expect if qid==11162 and actor in(3,3075)else []),events
   for id,x,y,z in events:
    assert x==130 and y==16.5 and z==(12-323 if id==1521 else 12+225)
 print('PASS 1,400 simulated action updates. Normal, enraged and restored materials, unchanged control hunts, and no sac posts on spit.')
 print('PASS The compiled code sends one ground clutch, one hatch and both bomb requests to the GU effects interface with the expected offsets.')
