"""Execute the release's ARM instructions. Native game services are simulated."""
from upgrade18 import *
from sweeps18 import STATE,FRONT,BACK
from test17 import Hunt,Q,ROOT,A,RAM,REC,MAIN,SP,MATS,fp
from oldtests import regress
from arcpack import read
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import *
from struct import pack
from pathlib import Path
FLAGS=0x10400
MASK=0x30000
def regular(g):
    c=g.cpu
    regs=[UC_ARM_REG_R0+i for i in range(13)]+[UC_ARM_REG_SP,UC_ARM_REG_LR]
    for i,r in enumerate(regs):c.reg_write(r,23+i)
    c.reg_write(UC_ARM_REG_R0,A)
    c.reg_write(UC_ARM_REG_SP,SP)
    c.reg_write(UC_ARM_REG_LR,RAM+0x5060)
    bef=[c.reg_read(i) for i in regs]
    if not g.u(A+0x1428):
        # Stop at PreWater's handoff. The base handler requires a live
        # record for all actors on this path, even without this patch.
        fence=c.hook_add(UC_HOOK_CODE,lambda cpu,*args:cpu.emu_stop(),begin=ROOT+0x181700,end=ROOT+0x181700)
        c.emu_start(ROOT+0x118b44,ROOT+0x7d50,count=12000)
        c.hook_del(fence)
        assert c.reg_read(UC_ARM_REG_PC)==ROOT+0x181700
        assert c.reg_read(UC_ARM_REG_R0)==SP-32 and g.u(SP-32)==A
        c.reg_write(UC_ARM_REG_SP,SP)
        return
    c.emu_start(ROOT+0x118b44,ROOT+0x7d50,count=12000)
    assert c.reg_read(UC_ARM_REG_PC)==ROOT+0x7d50
    assert [c.reg_read(i) for i in regs]==bef

def visible(old,d,boss):
    for version,code in [(17,old),(18,d)]:
        g=Hunt(code,boss)
        c=g.cpu
        c.mem_write(MAIN+PLAYER_AREA,assemble(0,'mov r0,#6;bx lr'))
        log=[]
        c.hook_add(UC_HOOK_MEM_WRITE,lambda c,op,addr,n,v,u:log.append(v),begin=A+0x110,end=A+0x110)
        g.w(A+12,FLAGS)
        g.expected_draw=0x800 if version==18 else 0
        g.frame(True,0,bits=0x10842)
        gaps=sum(v&MASK==0 for v in log)
        assert gaps==int(version==17),(log,gaps)
        assert bool(g.u(A+12)&0x800)==(version==18)
        print(f'PASS v{version} test with group 16 initially active, group 17 off and unit draw flag cleared. Writes with neither mesh enabled = {gaps}. Unit draw enabled after callback = {bool(g.u(A+12)&0x800)}.')
    count=0
    for area in (6,5,0,255):
        g.w(A+0x1054,area)
        for bits in (0,1,0x10000,0x10001,0x20000,0xffffffff):
            for slot in (0,1,None):
                g.load()
                if slot!=None:g.w(MATS+4*slot,0)
                for kind in (False,True,'unit'):
                    for rage in (0,1,0):
                        g.w(A+12,FLAGS)
                        g.expected_draw=0x800 if area==6 else 0
                        g.w(A+0x110,bits)
                        log.clear()
                        if kind=='unit':regular(g)
                        else:g.frame(kind,rage,bits=bits)
                        assert log and all(x&MASK in (65536,131072) for x in log),(bits,log)
                        assert all(bool(x&1)==bool(x&0x20000)for x in log)
                        if slot!=None:assert all(x&MASK==(65536 if slot==1 else 131072)for x in log)
                        assert g.u(A+12)==FLAGS|g.expected_draw
                        count+=1
    print(f'PASS {count} frame, action and parts checks with one or both slots loaded, disabled or duplicated groups, rage cycles, other areas and invalid room values. No intermediate empty or double body masks.')
    g.load();g.w(A+0x1054,6)
    for actor,q,post,alive,valid,ok in [(3,0,Q,1,1,1),(3075,11159,Q,1,1,1),(3,Q,11159,1,1,0),(3,Q,0,0,1,0),(3,Q,0,1,0,0),(3,11159,0,1,1,0),(0x103,Q,0,1,1,0),(0x1c2c,Q,0,1,1,0)]:
        for p,v in ((A+0xb5f0,actor),(RAM+0xa0e0,q),(RAM+0xbd68,post),(A+0x1428,REC*valid),(REC+0x370,5000*alive),(A+12,FLAGS),(A+0x110,0)):g.w(p,v)
        regular(g)
        assert g.u(A+12)==FLAGS|(ok<<11) and bool(g.u(A+0x110))==bool(ok)
    print('PASS Unit update controls for posted quests, other hunts, Red Khezu, Giggi and defeated actors. Missing record tested up to the original handler.')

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
            assert r[0:2]==[A,1] and r[2] in (4,62) and r[3]==0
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

def attacks(d,boss):
    g=Battle(d,boss)
    steps=0
    data=read(boss)[1];s=data[651][2]
    for group,want in [(29,[(3,0,0),(102,3,2),(100,102,2)]),(4,[(140,141,2),(141,142,2),(142,143,2)]),(14,[(140,141,2),(141,142,2),(142,143,2)])]:
        n,p=up('<2I',s,16+group*8)
        assert [up('<3H',s,p+48*k)for k in range(n)]==want
        assert all(0<up('<f',s,p+48*k+12)[0]<=145 for k in range(n))
    for speed in (1,2.5):
        for part,bank in enumerate((FRONT,BACK)):
            for i,(a,b,x,y) in bank.items():
                g.attacks.clear();g.clears.clear()
                motion=512+i
                g.w(A+0x73e8,100+i)
                t=0
                while t<y+3:
                    for _ in range(2 if speed==2.5 else 1):
                        g.run(motion,t,state=int(t>=(a+b)//2),actor=3075 if speed==2.5 else 3,q=0 if speed==2.5 else Q,posted=Q if speed==2.5 else 0)
                        steps+=1
                    t+=speed
                assert len(g.attacks)==2,(motion,g.attacks)
                for k,(m,t,start,duration,power,reaction,shape) in enumerate(g.attacks):
                    lo,end=((a,b),(x,y))[k]
                    assert m==motion and lo<=t<lo+speed and start==0 and int(t)+duration==end
                    assert (power,reaction,shape)==(((30,2,29),(50,2,29)),((25,1,4),(40,2,14)))[part][k]
                assert g.u(REC+0xa84)==65535 and len(g.clears)==4
                assert not g.u(ROOT+STATE+24)
                if speed==1:print(f'PASS Motion {motion:#05x}, {"head and neck" if not part else "tail"}, active frames {a}–{b-1} and {x}–{y-1}.')
    for before,after in g.copied:
        assert all(i in (2,3,4,5,6,7,25) for i,(a,b) in enumerate(zip(before,after)) if a!=b)
    print(f'PASS {steps} action samples at two playback rates, including repeated frames. One native attack request per swing, separate light and strong passes, and slot release at recovery.')
    g.attacks.clear()
    for mot in (0x201,0x202):
        for kw in ({'q':11159},{'actor':259},{'posted':11159},{'hp':0}):
            g.run(mot,40,**kw)
    assert not g.attacks
    g.run(0x201,44)
    assert len(g.attacks)==1
    g.run(0x229,45)
    assert g.u(REC+0xa84)==65535
    g.run(0x201,45)
    g.w(REC+0xa84,5001)
    g.run(0x201,57)
    assert g.u(REC+0xa84)==5001
    g.mismatch=True
    g.run(0x201,89)
    assert g.copied[-1][0]==g.copied[-1][1]
    print('PASS Interruption ends the owned hit. A newer hit in the same slot is preserved. No copy changes for an unrelated owner. No sweep arms on other hunts, Red Khezu or dead actors.')
    g.cpu.mem_write(ROOT+STATE-4,b'\x83'*44)
    g.cpu.reg_write(UC_ARM_REG_SP,SP)
    g.cpu.reg_write(UC_ARM_REG_R4,RAM+0xa000)
    g.cpu.emu_start(ROOT+0x11704c,ROOT+0x2d5c0,count=900)
    assert bytes(g.cpu.mem_read(ROOT+STATE-4,44))==b'\x83'*4+bytes(36)+b'\x83'*4
    print('PASS Quest initialization clears exactly the 36 new sweep bytes in the reserved region.')

def verify(old,data):
    assert module(old[NS])==data and len(old[NS])==len(data)
    allowed=set(range(160,192))
    for off,a,b in edits():allowed.update(range(off+256,off+256+len(a)))
    assert all(i in allowed for i,(x,y) in enumerate(zip(old[NS],data))if x!=y)
    for k,h in INPUTS.items(): assert digest(old[k])==h
    visible(old[NS],data,old[BOSS])
    attacks(data,old[BOSS])
    regress(old,data)
if __name__=='__main__':
    data=Path('Patch',NS).read_bytes()
    boss=Path('prior',BOSS).read_bytes()
    visible(Path('prior',NS).read_bytes(),data,boss)
    attacks(data,boss)
