from regression import Fight,maps,zones,up,read
import regression as reg
POOL=0x251e00
from harness14 import A,MATS,RAM,ROOT,REC,MAIN,Q,SP,layout
import math
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import *
from struct import pack,unpack
TABLE=RAM+0x52000
END=MAIN+0x75224
THINK=MAIN+0x82510
MGR=RAM+0x50000
SLOTS=RAM+0x60000
MGR_PTR=MAIN+0x1851fe0
ALLOWED={0x102c,0x1c2c}
SIZES=[0x60,0x64,0x68,0xc1ac,0xc1b0]
def fp(x):return unpack('<I',pack('<f',x))[0]
class Hunt(Fight):
    def __init__(self,module,boss):
        rows,clips=maps(boss)
        super().__init__(module,layout(boss),zones(module,rows),clips)
        self.cpu.mem_map(MAIN+0x2127000,4096)
        self.cpu.mem_map(0x3000000,0x140000)
        self.w(TABLE+247*4,END)
        for a in (0x75224,0x82510,0x5ceb4,0x6a4d8,0xb0a00,0xb0a24,0x183ad0,0x13efde8,0x13efdf4):
            self.cpu.hook_add(UC_HOOK_CODE,self.native,begin=MAIN+a,end=MAIN+a)
        self.reset()
    def slot(self,k,kind,area=6,hp=300,factor=.06):
        assert 1<=k<=9
        s=0x3000000+0x20000*k
        self.units[k]=s
        self.cpu.mem_write(s,bytes(0x20000))
        self.w(s,TABLE)
        self.w(s+0xb5f0,kind)
        self.w(s+0x1428,s+0xc000)
        self.w(s+0x1054,area)
        self.w(s+0xc370,hp)
        self.w(s+0x7420,1)
        self.w(s+0xc1ac,fp(1.38))
        self.w(s+0xc1b0,fp(factor))
        for p in SIZES[:3]:self.w(s+p,fp(factor*1.38))
        return s
    def reset(self,area=6,owner=1):
        self.load()
        self.units=[A]+[0]*9
        self.ends=[]
        self.requests=[]
        self.queue=True
        self.lookups=[]
        self.cpu.mem_write(ROOT+POOL,bytes(0x150))
        self.landings=[]
        self.w(MAIN+0x21270e0,MGR+0x400)
        self.w(REC+64,fp(50))
        self.w(REC+68,fp(100))
        self.w(REC+72,fp(250))
        self.w(REC+84,0)
        self.w(A+0x73e8,34)
        self.floor=102.
        self.w(MGR_PTR,MGR)
        self.w(A+0x7420,owner)
        self.w(A+0x1054,area)
        self.w(REC+0x1b4,0x1b760000)
        self.w(A+0xb624,0)
        self.area=area
        self.cross=False
        self.mot=0
        self.previous=-1
    def native(self,c,pc,size,_):
        r=[c.reg_read(UC_ARM_REG_R0+j) for j in range(4)]
        sp=c.reg_read(UC_ARM_REG_SP)
        assert sp%8==0
        ret=0
        if pc in (END,THINK):
            s=r[0]
            assert s in self.units[1:] and s!=0 and self.u(s+0xb5f0) in ALLOWED
            rec=self.u(s+0x1428)
            assert self.u(s+0x7420)==1 and self.u(rec+0x370)>0
            assert self.u(s+0x60)==fp(.78125)
            assert self.u(s+0x73e0)&255<10
            if pc==END:
                self.ends.append(s)
                self.w(s+0x73e0,0)
                self.w(s+0x73e8,(self.u(s+0x73e8)+1)&65535)
                self.w(s+0x72f0,int(self.queue))
            else:
                assert not r[1] and self.u(s+0x72f0)==0
                self.requests.append(s)
                self.w(s+0x72f0,1)
        elif pc==MAIN+0x5ceb4:
            assert r[0]==MGR and 0<=r[1]<10
            self.lookups.append(r[1])
            ret=self.units[r[1]]
        elif pc==MAIN+0xb0a24:
            assert r[:3]==[A,0,0]
            marker=c.reg_read(UC_ARM_REG_S0)
            assert marker in (fp(73),fp(161),fp(177),fp(219))
            ret=int(self.cross and marker in (fp(177),fp(219)))
        elif pc==MAIN+0xb0a00:
            assert r[0]==A
            ret=self.mot
        elif pc in [MAIN+0x13efde8,MAIN+0x13efdf4]:
            angle=unpack('<f',pack('<I',c.reg_read(UC_ARM_REG_S0)))[0]
            val=(math.sin if pc==MAIN+0x13efde8 else math.cos)(angle)
            c.reg_write(UC_ARM_REG_S0,fp(val))
        elif pc==MAIN+0x183ad0:
            assert r[0]==MGR+0x400 and r[3]==self.area and self.u(sp+8)==64
            x,y,z,_=unpack('<4f',c.mem_read(r[1],16))
            assert unpack('<4f',c.mem_read(r[2],16))==(x,y-600,z,0.)
            self.landings.append((x,z))
            if self.floor is not None:
                self.w(self.u(sp),1)
                c.reg_write(UC_ARM_REG_S0,fp(self.floor))
        elif pc==MAIN+0x6a4d8:
            raise AssertionError('obsolete pack call')
        else:raise AssertionError(pc)
        for i in [1,2,3,12]:c.reg_write(UC_ARM_REG_R0+i,0xbab11111+i)
        c.reg_write(UC_ARM_REG_R0,ret)
        c.reg_write(UC_ARM_REG_PC,c.reg_read(UC_ARM_REG_LR))
    def run(self,mot,t,prev=None,**kw):
        if prev is not None:self.previous=prev
        self.w(A+0x500,fp(t))
        self.mot=mot;self.tick=t
        self.lookups.clear()
        self.frame(False,kw.pop('state',0),**kw)
        assert self.lookups in ([],list(range(10)))
        self.previous=t
class Battle(Hunt):
    def __init__(self,d,boss):
        super().__init__(d,boss)
        self.attacks=[];self.clears=[];self.serial=125
        self.hde=read(boss)[1][650][2]
        self.copied=[]
        self.mismatch=False
        for pc in (MAIN+0x7dc2c,MAIN+0x7e048,ROOT+0x3d18,ROOT+0x81c0):
            self.cpu.hook_add(UC_HOOK_CODE,self.hit,begin=pc,end=pc)
    def hit(self,c,pc,n,_):
        r=[c.reg_read(UC_ARM_REG_R0+i) for i in range(4)]
        sp=c.reg_read(UC_ARM_REG_SP)
        assert sp%8==0
        if pc==MAIN+0x7e048:
            assert r[:2]==[A,1]
            self.clears.append(self.tick)
            self.w(REC+0xa84,0xffff)
            c.reg_write(UC_ARM_REG_PC,c.reg_read(UC_ARM_REG_LR))
        elif pc==MAIN+0x7dc2c:
            assert r[0:2]==[A,1] and r[2] in (4,62,65) and r[3]==0
            self.saved=c.reg_read(UC_ARM_REG_LR),sp
            c.reg_write(UC_ARM_REG_PC,ROOT+0x128c34)
        elif pc==ROOT+0x3d18:
            assert r[:2]==[A,1] and sp==self.saved[1]
            self.request=r
            start=16+r[2]*32
            self.row=self.hde[start:start+32]
            # Model GU's attackEx prologue and the 32-byte record copy,
            # then run both the new selector and the old frenzy callback.
            self.w(sp-128+20,REC+(4 if self.mismatch else 0))
            c.mem_write(sp-128+24,self.row)
            c.reg_write(UC_ARM_REG_SP,sp-128)
            c.reg_write(UC_ARM_REG_PC,ROOT+0x128ca0)
        else:
            assert sp==self.saved[1]-128
            row=bytes(c.mem_read(sp+24,32))
            self.copied.append((self.row,row))
            self.attacks.append((self.mot,self.tick,*up('<4H',row),row[25]))
            self.serial+=1
            self.w(REC+0xa84,self.serial)
            c.reg_write(UC_ARM_REG_SP,self.saved[1])
            c.reg_write(UC_ARM_REG_PC,self.saved[0])

def test():
 from pathlib import Path
 from sweepfix import REGULAR as bpath
 src=base=Path('Patch')
 ns='exefs/subsdk1'
 module=(base/ns).read_bytes()
 for qid,private,path,table in [(11162,3075,src/bpath,0x178f40),(11163,3331,base/bpath.replace('_12','_13'),0x173200)]:
  reg.DATA=table
  g=Battle(module,path.read_bytes())
  for actor in (3,private):
   for q,pp in [(qid,0),(0,qid),(11208,qid),(qid,22325-qid)]:
    for late in (True,False):
     g.load()
     for state in (0,1,0,1,1,0):
      g.frame(late,state,actor=actor,q=q,posted=pp)
      g.confirm(state==1)
  print('PASS',qid,'calm, rage, recovery through both paths, materials and hitzones')
  for i,(move,fire) in enumerate([(0x20c,160),(0x401,144),(0x21c,160),(0x225,144),(0x201,38),(0x202,19)]):
   g.reset()
   g.w(A+0x73e8,i+100)
   g.attacks.clear()
   for tick in [0,14,fire-1,fire,fire,fire+1,fire+25,fire+30,193,219,232,248]:
    g.run(move,tick,q=qid,actor=private,state=int(tick>=fire))
    if qid==11163:assert not g.lookups and not g.requests and not g.landings
   if i<2:
    expected=[(move,fire,0,30,60,2,20)] if qid==11163 else []
    assert g.attacks==expected,(g.attacks,expected)
    if expected:assert g.copied[-1][1][12]==65 and g.copied[-1][1][18]==0
   if i in (2,3):assert not g.attacks
   if i>=4:assert g.attacks and g.attacks[0][1]==fire
  print('PASS',qid,'manual requests, hold suppression, sweep controls and no duplicated hits')
if __name__=='__main__':test()
