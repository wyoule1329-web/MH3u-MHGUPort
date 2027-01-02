"""CPU tests of the actual v13 module with synthetic quest and monster data.
The manager, engine calls and game-owned actors are simulated."""
from regression import Fight,maps,zones,regression
from harness12 import A,MATS,RAM,ROOT,REC,MAIN,Q,SP,layout
from brood13 import V12,patch,blocks,digest
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import *
from struct import pack,unpack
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
        for a in (0x5ceb4,0x6a4d8,0xb0a00,0xb0a24):
            self.cpu.hook_add(UC_HOOK_CODE,self.native,begin=MAIN+a,end=MAIN+a)
        self.reset()
    def slot(self,k,kind,area=6,hp=300,factor=.06):
        assert 1<=k<=9
        s=SLOTS+0x10000*k
        self.units[k]=s
        self.cpu.mem_write(s,bytes(65536))
        self.w(s+0xb5f0,kind)
        self.w(s+0x1428,s+0xc000)
        self.w(s+0x1054,area)
        self.w(s+0xc370,hp)
        self.w(s+0xc1ac,fp(1.38))
        self.w(s+0xc1b0,fp(factor))
        for p in SIZES[:3]:self.w(s+p,fp(factor*1.38))
        return s
    def reset(self,area=6,owner=1):
        self.load()
        self.units=[A]+[0]*9
        self.events=[]
        self.lookups=[]
        self.triggers=[]
        self.w(MGR_PTR,MGR)
        self.w(A+0x7420,owner)
        self.w(A+0x1054,area)
        self.w(REC+0x1b4,0x1b760000)
        self.w(A+0xb624,0)
        self.area=area
        self.accept=True
        self.mot=0
        self.previous=-1
    def native(self,c,pc,size,_):
        r=[c.reg_read(UC_ARM_REG_R0+j) for j in range(4)]
        sp=c.reg_read(UC_ARM_REG_SP)
        assert sp%8==0
        ret=0
        if pc==MAIN+0x5ceb4:
            assert r[0]==MGR and 0<=r[1]<10
            self.lookups.append(r[1])
            ret=self.units[r[1]]
        elif pc==MAIN+0xb0a00:
            assert r[0]==A
            ret=self.mot
        elif pc==MAIN+0xb0a24:
            assert r[:3]==[A,0,0]
            tick=unpack('<f',pack('<I',c.reg_read(UC_ARM_REG_S0)))[0]
            assert c.reg_read(UC_ARM_REG_S1)==0
            assert tick=={0x20c:180,0x401:222}[self.mot]
            self.triggers.append(tick)
            ret=int(self.previous<tick<=self.tick)
        elif pc==MAIN+0x6a4d8:
            args=r+[self.u(sp+4*i) for i in range(8)]
            assert args==[MGR,0x1b76,0x102c,0,self.area,255,1,2,9,255,0,0],args
            assert self.u(A+0x7420)==1
            self.events.append((self.mot,self.tick,self.area))
            if self.accept:
                k=self.units.index(0)
                self.slot(k,0x102c,self.area)
            ret=0x8bad1234 if self.accept else 0
        else:raise AssertionError(pc)
        for i in [1,2,3,12]:c.reg_write(UC_ARM_REG_R0+i,0xbab11111+i)
        c.reg_write(UC_ARM_REG_R0,ret)
        c.reg_write(UC_ARM_REG_PC,c.reg_read(UC_ARM_REG_LR))
    def run(self,mot,t,prev=None,**kw):
        if prev is not None:self.previous=prev
        self.mot=mot;self.tick=t
        self.lookups.clear()
        self.frame(False,kw.pop('state',0),**kw)
        assert self.lookups in ([],list(range(10)))
        self.previous=t
    def snapshot(self,s):
        return bytes(self.cpu.mem_read(s,65536))
    def check_size(self,s,original,active=True):
        target=bytearray(original)
        if active:
            for off in SIZES:
                target[off:off+4]=pack('<f',1. if off==0xc1b0 else .78125)
        assert self.snapshot(s)==target
    def late(self,s,q=Q,post=0):
        c=self.cpu
        self.w(RAM+0xa0e0,q);self.w(RAM+0xbd68,post)
        regs=[UC_ARM_REG_R0+i for i in range(13)]+[UC_ARM_REG_SP,UC_ARM_REG_LR]
        for i,r in enumerate(regs):c.reg_write(r,i+23)
        c.reg_write(UC_ARM_REG_R4,s)
        c.reg_write(UC_ARM_REG_SP,SP)
        c.reg_write(UC_ARM_REG_LR,RAM+0x5060)
        before=[c.reg_read(r) for r in regs]
        c.emu_start(ROOT+0x119424,ROOT+0x82f0,count=15000)
        assert c.reg_read(UC_ARM_REG_PC)==ROOT+0x82f0
        assert before==[c.reg_read(r) for r in regs]

def test_hatch(new,boss):
    g=Hunt(new,boss)
    n=0
    for kind in (0x102c,0x1c2c,0x2c,0x1022,0x1031,0x100d):
        for q,post in [(Q,0),(0,Q),(11159,Q),(11159,0),(Q,11208)]:
            for area in (0,2,3,4,5,6,7,255):
                for hp in (0,320):
                    s=g.slot(1,kind,area,hp)
                    before=g.snapshot(s)
                    active=(post or q)==Q and kind in ALLOWED and 2<=area<=6 and hp>0
                    for _ in range(2):
                        g.late(s,q,post)
                        g.check_size(s,before,active)
                        n+=1
    print('PASS',n,'post-parts calls. On eligible live actors only the three model scale components and two size factors changed. Repeated updates did not compound.')
    for mot,cross,end in [(0x20c,180,188),(0x401,222,230)]:
        for q,posted,boss_id in [(Q,0,3),(0,Q,3075)]:
            for area in range(2,7):
                g.reset(area)
                old=g.slot(1,0x102c,area);other=g.slot(2,0x1022,area)
                resident=g.snapshot(old);control=g.snapshot(other)
                for t in (0,60,100,cross-2,cross-1):
                    g.run(mot,t,q=q,posted=posted,actor=boss_id)
                    assert g.events==[]
                g.check_size(old,resident)
                g.run(mot,cross+1,q=q,posted=posted,actor=boss_id,state=1)
                assert g.events==[(mot,cross+1,area)]*3
                born=[(s,g.snapshot(s)) for s in g.units[3:6]]
                for t in (cross+1,cross+3,end,end+1):
                    g.run(mot,t,q=q,posted=posted,actor=boss_id,state=1)
                    assert len(g.events)==3
                for i in range(6):
                    g.run(0x203,i,q=q,posted=posted,actor=boss_id)
                    g.confirm(False)
                assert len(g.events)==3
                for s,initial in born:
                    assert s in g.units
                    g.check_size(s,initial)
                    g.w(s+0xc1b0,fp(.025))
                    g.w(s+0x60,fp(.025))
                    g.late(s,q,posted)
                    g.check_size(s,initial)
                assert g.snapshot(other)==control
    print('PASS Both hatch motions, rooms 2–6, local and posted quest. Three native pack requests per open hatch, including skipped frame crossings. The simulated new actors keep HP and scale across the next action.')
    for mot in [0x21c,0x225,0x203,0x100,0x20b,0x20d,0x402]:
        g.reset()
        g.run(mot,240,0)
        assert not g.events
    for kwargs in [dict(actor=259),dict(actor=0x102c),dict(q=11159),dict(posted=11208),dict(valid=False),dict(hp=0)]:
        g.reset()
        g.run(0x20c,181,179,**kwargs)
        assert not g.events
    for owner,area in [(0,6),(2,6),(1,1),(1,7),(1,255)]:
        g.reset(area,owner);g.run(0x20c,182,179)
        assert not g.events
    g.reset();g.run(0x20c,177);g.run(0x21c,180)
    assert not g.events
    g.reset();g.accept=False;g.run(0x20c,180,177);g.run(0x20c,186)
    assert len(g.events)==3
    g.reset();g.w(MGR_PTR,0);g.run(0x20c,180,177)
    assert not g.events
    print('PASS No summon on bombs, ranged spit, other motions, interruptions before handoff, non-owner, missing manager, dead boss, unrelated IDs or quests. No retry storm on rejected requests.')
    for occupants in range(10):
        for family in range(occupants+1):
            g.reset()
            for k in range(1,occupants+1):
                g.slot(k,0x102c if k<=family else 0x101a)
            g.run(0x401,222,219)
            expected=max(0,min(3,9-occupants,5-family))
            assert len(g.events)==expected
    print('PASS All 55 occupancy combinations. At most three requests, bounded by empty manager slots and a total of five live Giggi in the room.')

    g.reset()
    # Include a different area, a corpse and an incomplete record.
    g.slot(1,0x102c,5)
    dead=g.slot(2,0x102c,6,0)
    loading=g.slot(3,0x102c,6)
    g.w(loading+0x1428,0)
    dead_before, loading_before=g.snapshot(dead),g.snapshot(loading)
    g.run(0x20c,180,179)
    assert len(g.events)==3
    g.run(0x20c,195)
    g.run(0x20c,274)
    g.run(0x20c,192)
    assert len(g.events)==3
    g.run(0x203,0)
    g.run(0x401,223,220)
    assert len(g.events)==5
    g.run(0x203,0)
    g.run(0x20c,180,179)
    assert len(g.events)==5
    assert (g.snapshot(dead),g.snapshot(loading))==(dead_before,loading_before)
    g.w(g.units[4]+0xc370,0)
    g.run(0x203,1)
    g.run(0x401,222,221)
    assert len(g.events)==6
    g.run(0x203,0)
    g.run(0x20c,182,175)
    assert len(g.events)==6
    print('PASS Multiple clutches, motion loop, mixed areas, missing records, dead actors and refilling a vacancy. New calls in successive hatches were 3, 2, 0, 1, 0.')

def verify(old,new,boss):
    assert digest(old)==V12 and patch(old)==new
    allow=set(range(160,192))
    for p,b in blocks():allow.update(range(256+p,256+p+len(b)))
    assert len(new)==len(old) and all(i in allow for i,(a,b) in enumerate(zip(old,new)) if a!=b)
    test_hatch(new,boss)
    regression(old,new,boss)
