"""CPU tests of the actual v14 module with synthetic quest and monster data.
The manager, engine calls and game-owned actors are simulated."""
from regression import Fight,maps,zones,regression
from harness14 import A,MATS,RAM,ROOT,REC,MAIN,Q,SP,layout
from upgrade14 import *
import math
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
        self.cpu.mem_map(MAIN+0x2127000,4096)
        for a in (0x5ceb4,0x6a4d8,0xb0a00,0x183ad0,0x13efde8,0x13efdf4):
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
        self.w(s+0x7420,1)
        self.w(s+0xc1ac,fp(1.38))
        self.w(s+0xc1b0,fp(factor))
        for p in SIZES[:3]:self.w(s+p,fp(factor*1.38))
        return s
    def reset(self,area=6,owner=1):
        self.load()
        self.units=[A]+[0]*9
        self.events=[]
        self.lookups=[]
        self.cpu.mem_write(ROOT+CTX,bytes(76))
        self.landings=[]
        self.w(MAIN+0x21270e0,MGR+0x400)
        self.w(REC+64,fp(50))
        self.w(REC+68,fp(100))
        self.w(REC+72,fp(250))
        self.w(REC+84,0)
        self.w(A+0x73e8,34)
        self.floor=102.
        self.received=0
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
        self.w(A+0x500,fp(t))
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
    for mot,cross,end in [(0x20c,166,188),(0x401,208,230)]:
        for q,posted,boss_id in [(Q,0,3),(0,Q,3075)]:
            for area in range(2,7):
                g.reset(area)
                old=g.slot(1,0x102c,area)
                other=g.slot(2,0x1022,area)
                resident=g.snapshot(old)
                control=g.snapshot(other)
                for t in (0,50,cross-1):
                    g.run(mot,t,q=q,posted=posted,actor=boss_id)
                    assert not g.events
                g.check_size(old,resident)
                for t in range(cross+2,end+1):
                    g.run(mot,t,q=q,posted=posted,actor=boss_id,state=1)
                    g.confirm(True)
                assert [ev[1] for ev in g.events]==[cross+2,cross+6,cross+10]
                assert g.landings==[(117.,1044.),(629.,599.),(-541.,566.)]
                born=g.units[3:6]
                for s,(x,z) in zip(born,g.landings):
                    assert unpack('<3f',g.cpu.mem_read(s+0xc040,12))==(x,102.,z)
                    assert g.u(s+0xc370)==300
                    assert all(g.u(s+off)==fp(.78125) for off in SIZES[:4])
                    g.w(s+0xc1b0,fp(.01))
                    g.w(s+0x60,fp(.05))
                    g.late(s,q,posted)
                    assert g.u(s+0x60)==fp(.78125) and g.u(s+0xc1b0)==fp(1.)
                    g.w(s+0xc040,fp(x+85.))
                snapshots=[g.snapshot(s) for s in born]
                g.w(A+0x73e8,35)
                for t in range(126):
                    g.run(0x203,t,q=q,posted=posted,actor=boss_id)
                assert g.units[3:6]==born and [g.snapshot(s) for s in born]==snapshots
                assert len(g.events)==len(g.landings)==3 and g.u(ROOT+CTX+20)==0
                g.check_size(old,resident)
                assert g.snapshot(other)==control
    print('PASS 20 hatches across both motions and rooms 2–6, local and posted quest IDs. Simulated newborns receive their floor positions once, retain size, HP and subsequent movement through 126 updates after the attack. Residents keep their positions.')
    for mot in (0x21c,0x225,0x203,0x100,0x20b,0x20d,0x402):
        g.reset()
        for t in [166,176,208,211]:g.run(mot,t)
        assert not g.events
    for kwargs in [dict(actor=259),dict(actor=0x102c),dict(q=11159),dict(posted=11208),dict(valid=False),dict(hp=0)]:
        g.reset()
        g.run(0x20c,181,**kwargs)
        assert not g.events
    for owner,area in [(0,6),(2,6),(1,1),(1,7),(1,255)]:
        g.reset(area,owner);g.run(0x20c,182)
        assert not g.events
    for t in (-1,0,165.99,192,255,1e9,float('nan'),float('inf')):
        g.reset();g.run(0x20c,t);g.run(0x21c,180)
        assert not g.events
    g.reset();g.w(MGR_PTR,0);g.run(0x20c,180)
    assert not g.events
    print('PASS No new hatch on bombs, spit, unrelated or interrupted motions, invalid frames, other quests, other IDs, non-owners or a dead boss.')
    for occupants in range(10):
        for family in range(occupants+1):
            g.reset()
            for k in range(1,occupants+1):
                g.slot(k,0x102c if k<=family else 0x101a)
            for t in range(208,223):g.run(0x401,t)
            expected=max(0,min(3,9-occupants,5-family))
            assert len(g.events)==expected
    print('PASS 55 occupancy combinations. Capacity limited by vacant slots and five live Giggi per room.')
    g.reset();g.accept=False
    for t in range(140):
        if t==13:g.accept=True
        g.run(0x20c if t<12 else 0x203,177+t)
    assert len(g.events)==6 and len(g.landings)==3 and all(x[0]==0x203 for x in g.events[3:])
    g.reset();g.accept=False
    for t in range(175):
        g.run(0x401 if t<15 else 0x203,211+t)
    assert len(g.events)==9 and len(g.landings)==0
    g.reset()
    for t in range(11):g.run(0x20c,170+t)
    assert len(g.events)==len(g.landings)==3
    g.units[2]=0
    g.w(g.units[3]+0xc370,0)
    g.run(0x203,0)
    g.units[3]=0
    for t in range(165):g.run(0x203,t)
    assert len(g.events)==4 and len(g.landings)==4
    assert g.units[1] and g.units[2] and not g.units[3]
    print('PASS Rejected initial requests were retried even after the motion ended. Repeated rejection stops at three passes. Loss of one uncredited slot and one observed kill causes only one replacement.')
    for floor in (None,420.,-500.,float('nan')):
        g.reset();g.floor=floor
        for t in range(15):g.run(0x401,208+t)
        assert len(g.landings)==3
        assert all(g.cpu.mem_read(p+0xc040,12)==bytes(12) for p in g.units[1:4])
    for yaw in [0,16384,32768,49152,12345]:
        g.reset();g.w(REC+84,yaw)
        for t in range(12):g.run(0x401,211+t)
        a=yaw*math.pi/32768.
        for (x,z),(dx,dz) in zip(g.landings,[(67,794),(579,349),(-591,316)],strict=True):
            assert abs(x-50-dx*math.cos(a)-dz*math.sin(a))<.002
            assert abs(z-250-dz*math.cos(a)+dx*math.sin(a))<.002
    g.reset();g.accept=False;g.run(0x401,210)
    g.accept=True
    for i in range(1,4):g.slot(i,0x102c,6)
    for t in range(50):g.run(0x203,t)
    assert len(g.events)==1 and len(g.landings)==3
    for stop in ['serial','room','owner','death','manager','record','unit']:
        g.reset()
        g.accept=False;g.run(0x401,211)
        if stop=='serial':g.w(A+0x73e8,0)
        if stop=='room':g.w(A+0x1054,5)
        if stop=='owner':g.w(A+0x7420,0)
        if stop=='manager':g.w(MGR_PTR,0)
        if stop=='record':g.w(ROOT+CTX+4,0)
        if stop=='unit':g.w(REC+0x1b4,0x12340000)
        for t in range(43):g.run(0x203,t,hp=0 if stop=='death' else 2000)
        assert len(g.events)==1 and g.u(ROOT+CTX+20)==0
    print('PASS Ground misses, elevation limits, five orientations, delayed actor registration and cancellation on room, owner, unit, manager or hunt changes.')

def test_visibility(new,boss):
    g=Hunt(new,boss)
    # Exercise the descriptor index from both real body materials.
    m=read(boss)[1][5][2]
    desc=RAM+0x40000
    for i,x in enumerate(g.objects):
        g.w(x+0x94,2)
        g.w(x+0x34,desc+i*512)
        g.w(desc+i*512+24,0x214dcdc1)
        g.w(desc+i*512+28,(desc+i*512+128)|5)
        if i<2:
            off=up('<I',m,24)[0]+60*(0 if i else 2)
            cb=up('<I',m,off+52)[0]+24
            assert up('<I',m,cb)[0]>>20==0x214 and up('<I',m,cb+8)[0]==0x6c801214
            assert up('<f',m,up('<I',m,off+52)[0]+up('<I',m,cb+4)[0]+12)[0]==1.
    def alpha(i):return desc+i*512+140
    n=0
    for late in (True,False):
        for bits in (0,1,0x10000,0x20000,0xffffffff,0xa360,0x842):
            for state in (0,1,0):
                for val in (0.,.01,.7,1.,float('nan')):
                    for i in range(6):
                        g.w(alpha(i),fp(val))
                    before=g.cpu.mem_read(desc,3072)
                    bits_out=g.frame(late,state,bits=bits)
                    assert bits_out&0x30000==0x20000
                    assert (bits_out&~1)&~0x20000 & 0x18c6 == bits&0x18c6
                    g.confirm(state==1)
                    for i in (0,1):before[alpha(i)-desc:alpha(i)-desc+4]=pack('<f',1.)
                    assert before==g.cpu.mem_read(desc,3072)
                    n+=1
    for addr,bad in [(desc+24,0x11000000),(desc+28,0),(g.objects[0]+0x94,0),(g.objects[0]+0x94,128),(g.objects[0]+0x34,0)]:
        original=g.u(addr);g.w(addr,bad)
        g.w(alpha(0),fp(.25));g.frame(True,1)
        assert g.u(alpha(0))==fp(.25)
        g.w(addr,original)
    for kw in ({'q':11159},{'actor':0x1022},{'hp':0}):
        g.w(alpha(1),0);g.frame(True,0,**kw)
        assert g.u(alpha(1))==0
    print('PASS',n,'combinations of forced fades, body group clears, rage and recovery. Only body transparency changes in the test material buffers. Unrelated hunts, inactive records and damaged descriptors stay untouched.')

def test_assets(old,new):
    a=read(old[BOSS])[1]
    b=read(new[BOSS])[1]
    assert len(a)==len(b)==672
    assert [i for i in range(672) if a[i]!=b[i]]==[6,7]
    assert [k[:2] for k in a]==[k[:2] for k in b]
    before,after=a[6][2],b[6][2]
    assert len(before)==len(after)
    changes={i for i,(x,y) in enumerate(zip(before,after)) if x!=y}
    gp,mt,msh=up('<3I',before,40)
    assert changes=={gp+17*32,gp+18*32}|{msh+i*48+4 for i in (5,6,14,15,22,23,24,28)}
    assert [up('<I',after,gp+i*32)[0] for i in range(19)]==[*range(18),100]
    x=xf.parse(a[7][2]);y=xf.parse(b[7][2])
    x['mPartsVisibleGroupList']['mpArray'][0]['mPartsVisibleInfo']['mpArray'][0]['パーツ番号']=17
    assert x==y
    print('PASS Only the group assignments and initial visibility changed in the boss archive. All six break rows, original maps, skin tracks, effects, motions, hitboxes and Gigginox rewards match v13.')
    a=read(old[GIGGI])[1];b=read(new[GIGGI])[1]
    assert len(a)==len(b)==336 and a[:331]==b[:331]
    for i in range(331,336):
        assert a[i][:2]==b[i][:2] and b[i][2][:5]==a[i][2][:5]
        h=b[i][2]
        assert len(h)==346 and h[5]==0 and h[6:26]==bytes([255])*20
        assert up('<BBH',h,26)==(100,1,539) and h[30:]==pack('<BBH',255,255,0)*79
    print('PASS Monster Essence x1 on every private Giggi body roll, item 539. The other 331 small monster resources match v13.')

def verify(old,new):
    assert list(old)==list(new)==list(INPUTS)
    assert module(old[NS])==new[NS]
    delta={i for i,(x,y) in enumerate(zip(old[NS],new[NS])) if x!=y}
    allowed=set(range(160,192))
    for p,a,b in edits():allowed.update(range(p+256,p+256+len(b)))
    assert delta<=allowed and len(old[NS])==len(new[NS])
    test_assets(old,new)
    test_visibility(new[NS],new[BOSS])
    test_hatch(new[NS],new[BOSS])
    regression(old[NS],new[NS],new[BOSS])
