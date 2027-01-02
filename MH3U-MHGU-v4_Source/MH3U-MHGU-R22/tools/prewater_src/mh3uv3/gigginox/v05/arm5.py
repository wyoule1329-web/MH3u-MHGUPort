"""Replay the shipped ARM hooks with controlled GU call boundaries."""
from siegecheck import *
from paths4 import src,qpath,read,ns,up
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
questrow=read((src/qpath).read_bytes())[1][19][2]
assert questrow[29]==0 and questrow[31:36]==bytes([1,3,0,1,0])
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
    assert (bits&0x10001)==(65536 if rage else 1)
    assert bits&0x294a==0x2042,hex(bits)
   else:assert bits==0x346b
   prev=t
  assert [x[0]for x in events]==(expect if qid==11162 and actor in(3,3075)else []),events
  for id,x,y,z in events:
   assert x==130 and y==16.5 and z==(12-323 if id==1521 else 12+225)
print('PASS 1,400 simulated action updates. Neutral, enraged and restored groups, unchanged control hunts, and no sac posts on spit.')
print('PASS The compiled code sends one ground clutch, one hatch and both bomb requests to the GU effects interface with the expected offsets.')
