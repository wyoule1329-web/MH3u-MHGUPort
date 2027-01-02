"""CPU tests of the actual v17 module with synthetic quest and monster data.
The manager, engine calls and game-owned actors are simulated."""
from regression import Fight,maps,zones,regression
from harness14 import A,MATS,RAM,ROOT,REC,MAIN,Q,SP,layout
from upgrade16 import *
from upgrade17 import module,edits,xf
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

def test_size(new,boss):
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
        if i in (0,1,3):
            off=up('<I',m,24)[0]+60*{0:2,1:0,3:5}[i]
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
                    assert bits_out&0x294a == 0x842
                    g.confirm(state==1)
                    for i in (0,1,3):before[alpha(i)-desc:alpha(i)-desc+4]=pack('<f',1.)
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


def entries(raw):
    d=read(raw)[1][1][2]
    end=64
    result={}
    for a,o in enumerate(up('<14I',d,8),1):
        if not o:continue
        assert o==end and d[o:o+8]==b'ESD\0\x14\x12\x15\x20'
        count=up('<H',d,o+8)[0]
        end=o+10+count*36
        result[a]=[d[i:i+36] for i in range(o+10,end,36)]
        assert all(row[5]==a and len(row)==36 for row in result[a])
    assert end==len(d)
    return result

def test_assets(old,new):
    before,after=[read(x[QUEST])[1] for x in (old,new)]
    assert len(before)==len(after)==20 and before[1][:2]==after[1][:2]
    assert before==after and old[GIGGI]==new[GIGGI]
    a,b=entries(old[QUEST]),entries(new[QUEST])
    assert a.keys()==b.keys() and sum(map(len,a.values()))==31 and sum(map(len,b.values()))==31
    for room in a:
        assert a[room][:2]==b[room][:2]
        if room in range(2,7):
            extra=b[room][2:]
            assert len(extra)==3 and [r[4] for r in extra]==[255,255,255]
            for i,(u,v) in enumerate(zip(a[room][2:],extra)):
                assert u==v and u[4]==255
                assert up('<H',v,28)[0]==YAW[i]
            assert all(r[:4]==bytes([44,16,2,205]) and r[6:12]==a[6][0][6:12] for r in extra)
            assert len({r[12:24] for r in b[room]})==5
        else:assert a[room]==b[room]
    species=lambda e:{r[:2] for rr in e.values() for r in rr}
    assert species(a)==species(b)
    print('PASS All 31 G2 small monster entries, including all 15 hatch reserves, and all 20 quest resources are unchanged.')
    assert all(up('<BBH',d,26)==(100,1,539) for _,_,d in read(new[GIGGI])[1][331:336])
    print('PASS Giggi archive unchanged. Monster Essence x1 in all five body carve tables.')
    return b

def actor(g,slot,row,mode='both'):
    kind=up('<H',row)[0]
    s=g.slot(slot,kind,row[5])
    rec=g.u(s+0x1428)
    g.w(s+0x73e8,1)
    g.w(rec+0x1b4,slot<<16)
    g.w(rec+0x5ce4,255 if mode=='coords' else row[4])
    g.cpu.mem_write(rec+64,row[12:24])
    if mode!='coords':g.w(rec+84,up('<H',row,28)[0])
    if mode=='heading':g.w(rec+64,fp(up('<f',row,12)[0]+17.25))
    return s

def dispatch(g,s,q=Q,posted=0):
    # From the 1.4 action trampoline through the real PreWater callback
    # to either branch target. Stop before resuming the external game.
    c=g.cpu
    g.w(RAM+0xa0e0,q);g.w(RAM+0xbd68,posted)
    regs=[UC_ARM_REG_R0+i for i in range(13)]+[UC_ARM_REG_SP,UC_ARM_REG_LR]
    for j,r in enumerate(regs):c.reg_write(r,300+j)
    c.reg_write(UC_ARM_REG_R4,s)
    c.reg_write(UC_ARM_REG_SP,SP)
    c.reg_write(UC_ARM_REG_LR,RAM+0x5060)
    before=[c.reg_read(r) for r in regs]
    stop=c.hook_add(UC_HOOK_CODE,lambda m,*args:m.emu_stop(),begin=ROOT+0x7dc0,end=ROOT+0x7dc0)
    c.emu_start(ROOT+0x110cb8,ROOT+0x7d98,count=12000)
    c.hook_del(stop)
    pc=c.reg_read(UC_ARM_REG_PC)-ROOT
    assert pc in (0x7dc0,0x7d98),hex(pc)
    assert before==[c.reg_read(r) for r in regs]
    return pc==0x7dc0

def xyz(g,s):
    return unpack('<3f',g.cpu.mem_read(g.u(s+0x1428)+64,12))

def test_hatch(data,boss,esd):
    g=Hunt(data,boss)
    count=0
    for mode in ('both','heading','coords'):
        for room in range(2,7):
            for mot,start,end in [(0x20c,177,188),(0x401,219,230)]:
                g.reset(room)
                # The fixture loads actual ESD rows before the first
                # animation. No game stub can spawn an actor later.
                rows=esd[room]
                wild=[actor(g,i+1,r)for i,r in enumerate(rows[:2])]
                brood=[actor(g,i+3,r,mode)for i,r in enumerate(rows[2:])]
                orig=[xyz(g,s)for s in wild]
                for s in wild:assert not dispatch(g,s)
                for s,row in zip(brood,rows[2:]):
                    g.w(s+0xc05c,fp(-86))
                    assert dispatch(g,s)
                    g.late(s)
                    assert xyz(g,s)==up('<3f',row,12) and g.u(s+0x60)==fp(1/512)
                    assert g.u(s+0xc05c)==0
                assert not g.ends and not g.requests
                for move,t in [(0x21c,162),(0x225,183),(0x203,177),(mot,0),(mot,start-1)]:
                    g.run(move,t)
                    assert not g.landings
                g.run(mot,start+2,state=1)
                assert g.landings==[(117.,1044.),(629.,599.),(-541.,566.)],g.landings
                assert not g.ends
                for s,(x,z) in zip(brood,g.landings):
                    assert not dispatch(g,s)
                    assert xyz(g,s)==(x,102.,z)
                    assert g.u(s+0xc370)==300 and g.u(s+0xc1b0)==fp(1)
                    assert all(g.u(s+o)==fp(.78125) for o in SIZES[:4])
                    assert g.u(s+0x72f0)==1 and g.ends.count(s)==1
                    g.w(s+0x72f0,0)
                    g.w(s+0x73e8,3)
                    g.w(s+0xc040,fp(x+93))
                    g.w(s+0xc010,fp(-5))
                    g.w(s+0xc370,144)
                # Advance well beyond the visual's last frame, let
                # actors take damage and move. No movement after release
                # should be undone, including on another clutch.
                g.run(mot,end)
                for t in range(140):g.run(0x203,t)
                assert g.u(ROOT+CTX+20)==0
                g.run(mot,start+5)
                for s,(x,z) in zip(brood,list(g.landings)):
                    assert not dispatch(g,s)
                    g.late(s)
                    assert xyz(g,s)==(x+93,102.,z)
                    assert g.u(s+0xc370)==144 and g.u(s+0xc010)==fp(-5)
                assert [xyz(g,s) for s in wild]==orig and len(g.landings)==3
                assert g.ends==brood and not g.requests
                count+=1
    print('PASS',count,'simulated clutch sequences across both laying motions and all five areas. The stored callbacks issue one action-end per hatchling through the simulated native interface. The harness checks retention of new positions, velocity and damage through 140 further boss updates and another hatch. The former pack API raises an error if reached.')

def edges(data,boss,esd):
    g=Hunt(data,boss)
    g.reset(6)
    def native_init():
        c=g.cpu
        c.reg_write(UC_ARM_REG_SP,SP)
        c.reg_write(UC_ARM_REG_R4,RAM+0xa000)
        c.emu_start(ROOT+0x11704c,ROOT+0x2d5c0,count=900)
        assert c.reg_read(UC_ARM_REG_PC)==ROOT+0x2d5c0
        assert c.reg_read(UC_ARM_REG_R0)==SP-32
        c.reg_write(UC_ARM_REG_SP,SP)
    g.cpu.mem_write(ROOT+POOL-4,b'\xA6'*0x158)
    native_init()
    vv=bytes(g.cpu.mem_read(ROOT+POOL-4,0x158))
    assert vv==b'\xA6'*4+bytes(240)+b'\xA6'*16+bytes(76)+b'\xA6'*8
    for q,posted in ((11159,0),(Q,11208),(0,0)):
        a=actor(g,1,esd[6][2])
        before=g.snapshot(a)
        assert not dispatch(g,a,q,posted)
        assert before==g.snapshot(a)
    for key in [3,259,0xc03,0x1031,0x100e,0x1022]:
        g.slot(1,key)
        before=g.snapshot(a)
        assert not dispatch(g,a)
        assert before==g.snapshot(a)
    a=actor(g,1,esd[6][2])
    for t in (float('nan'),-2.,float('inf'),0.,15.,176.9):
        g.run(0x20c,t)
        assert dispatch(g,a)
    g.run(0x203,0)
    assert dispatch(g,a)
    for area in (1,7,8,9,255):
        g.w(A+0x1054,area)
        g.run(0x20c,180)
        assert not g.landings and dispatch(g,a)
    g.w(A+0x1054,6)
    g.run(0x20c,180,hp=0)
    assert dispatch(g,a)
    g.run(0x20c,180,q=11208)
    assert dispatch(g,a)
    g.run(0x20c,180,q=0,posted=Q,actor=0xc03)
    assert not dispatch(g,a,0,Q) and len(g.landings)==1
    # A dead monster stays dead. Actual respawns are supplied only by
    # the game's own set management. Reuse the exact same slot here.
    g.w(a+0xc370,0)
    g.run(0x20c,182)
    assert g.u(a+0xc370)==0
    a=actor(g,1,esd[6][2])
    assert dispatch(g,a)
    g.run(0x20c,185)
    assert dispatch(g,a) and len(g.landings)==1
    g.run(0x203,1)
    g.run(0x401,222)
    assert not dispatch(g,a) and len(g.landings)==2
    # Quest retry with all pointers and native unit numbers reused.
    native_init()
    a=actor(g,1,esd[6][2])
    assert dispatch(g,a)
    g.run(0x20c,177)
    assert not dispatch(g,a)
    # Delayed slots, including one after the move is over.
    g.run(0x203,0)
    b=actor(g,2,esd[6][3])
    assert not dispatch(g,b) and xyz(g,b)==(629.,102.,599.)
    for t in range(122):g.run(0x203,t)
    c=actor(g,3,esd[6][4])
    assert dispatch(g,c)
    g.run(0x401,224)
    assert not dispatch(g,c)
    print('PASS Initial and repeated quests, cancellation, invalid frames, death and reuse of the same slot, late arrivals, timeout, unrelated dispatch and posted quest controls.')
    for m in (0x20c,0x401):
        g.reset(3)
        g.w(A+0xb624,1)
        a=actor(g,1,esd[3][2])
        g.run(m,0)
        assert dispatch(g,a)
        g.cross=True
        g.run(m,0)
        assert not dispatch(g,a) and len(g.landings)==1
        g.run(m,0)
        assert len(g.landings)==1
    print('PASS Independent engine frame-crossing signal on both motions when the sampled frame is stale.')
    for f in (None,float('nan'),401.,-201.):
        g.reset(4)
        g.floor=f
        row=esd[4][3]
        a=actor(g,1,row)
        g.run(0x401,220)
        assert not dispatch(g,a)
        assert xyz(g,a)==up('<3f',row,12)
    for yaw in (0,8192,16384,32768,49152):
        g.reset(2)
        g.w(REC+84,yaw)
        g.run(0x20c,180)
        g.run(0x203,0)
        a=actor(g,1,esd[2][2])
        g.late(a)
        assert not dispatch(g,a)
        x,y,z=xyz(g,a)
        t=yaw*math.pi/32768
        assert abs(x-50-67*math.cos(t)-794*math.sin(t))<.001
        assert abs(z-250+67*math.sin(t)-794*math.cos(t))<.001
    g.reset(6)
    a=actor(g,1,esd[5][2])
    g.run(0x20c,180)
    assert dispatch(g,a)
    g.area=5
    g.w(A+0x1054,5)
    g.run(0x203,0)
    b=actor(g,2,esd[6][3])
    assert dispatch(g,b) and dispatch(g,a)
    g.run(0x401,220)
    assert dispatch(g,b) and not dispatch(g,a)
    print('PASS Room isolation, five headings and fallback to quest ground positions on missing, invalid or out-of-range ground hits.')


def lifetime(old,new):
    boss=new[BOSS]
    for v,data in ((17,new),):
        g=Hunt(data[NS],boss)
        rows=entries(data[QUEST])[6]
        # Independently vary fields the old controller treated as proof
        # of despawn. We have no game trace implying one specific case.
        held=[]
        for case in ('steady','action number reset','room unavailable','unit changed','record missing'):
            g.reset(6)
            s=actor(g,3,rows[2])
            g.w(s+0x73e8,95)
            assert dispatch(g,s)
            g.run(0x20c,180)
            assert not dispatch(g,s)
            assert len(g.ends)==1
            g.w(s+0x72f0,0)
            if case=='action number reset':g.w(s+0x73e8,2)
            if case=='unit changed':g.w(s+0xc1b4,0x1a0000)
            if case=='room unavailable':
                g.w(s+0x1054,255)
                g.run(0x20c,191)
                g.w(s+0x1054,6)
            if case=='record missing':
                g.w(s+0x1428,0)
                g.run(0x20c,191)
                g.w(s+0x1428,s+0xc000)
            g.w(A+0x73e8,35)
            g.run(0x225,0)
            if dispatch(g,s):held.append(case)
            assert xyz(g,s)[1]==(-600. if case in held else 102.)
            assert g.u(s+0x60)==fp(1/512 if case in held else .78125)
        assert len(held)==0 and 'steady' not in held
        print(f'PASS v{v} with five controlled next-move sequences. Returned to waiting in {len(held)} cases. '+', '.join(held))
    print('These are controlled variations. No live trace identifies which, if any, occurred on Suyu.')
    g=Hunt(new[NS],boss)
    # Delayed ownership. Test an end handler with no think flag.
    g.reset(6)
    s=actor(g,3,rows[2])
    g.queue=False
    g.w(s+0x7420,0)
    g.run(0x401,223)
    for _ in range(4):assert not dispatch(g,s)
    assert not g.ends and not g.requests
    g.w(s+0x7420,1)
    for cat in [10,11]:
        g.w(s+0x73e0,cat)
        assert not dispatch(g,s)
        assert not g.ends
    g.w(s+0x73e0,1)
    assert not dispatch(g,s)
    assert g.ends==g.requests==[s]
    # Simulate loss of the queue. The new code may request another
    # evaluation but must never put this monster back or recast the end.
    retries=[]
    for i in range(1,91):
        g.w(s+0x72f0,0)
        assert not dispatch(g,s)
        if g.u(s+0x72f0):retries.append(i)
    assert retries==[12,48] and g.ends==[s] and g.requests==[s]*3
    g.reset(6)
    s=actor(g,3,rows[2])
    g.w(s+0x73e8,0xffff)
    g.run(0x401,226)
    for _ in range(90):assert not dispatch(g,s)
    assert not g.requests and g.ends==[s] and g.u(s+0x72f0)==1
    print('PASS Only the small actor dispatch issues the native action-end call. Delayed ownership, protected states, serial wrap, pending request and two bounded retries for a lost idle request.')
    # Simulate the engine acknowledging requests and changing actions.
    # Call both small-monster callbacks and the boss every update.
    # Check no overrides during 6 subsequent moves, including a repeat
    # clutch, and a serial rewind. Slot 1 remains a resident throughout.
    n=0
    for room in (5,6):
        g.reset(room)
        active=entries(new[QUEST])[room]
        wild=actor(g,1,active[1])
        newborn=[actor(g,3+i,x) for i,x in enumerate(active[2:])]
        for s in newborn:assert dispatch(g,s)
        g.run(0x20c,178)
        for s in newborn:
            assert not dispatch(g,s)
            assert g.u(s+0x72f0)==1
            g.w(s+0x72f0,0)
        for i in range(360):
            k=i//60
            mot=(0x203,0x21c,0x225,0x401,0x203,0x20c)[k]
            frame=i%60+(200 if k==3 else 150 if k==5 else 0)
            g.w(A+0x73e8,35+k)
            g.run(mot,frame,state=k%2)
            assert not dispatch(g,wild)
            for j,s in enumerate(newborn):
                if i%15==0:
                    g.w(s+0x73e0,(0x402,0x107,0x10a,0)[(i//15)%4])
                    g.w(s+0x73e8,(i//15*799+3)&4095)
                    g.w(s+0xc370,300-i//3)
                    g.w(s+0xc010,fp(.5+j))
                g.w(s+0xc040,fp(300*j+i))
                before=g.snapshot(s)
                assert not dispatch(g,s)
                g.late(s)
                assert g.snapshot(s)==before
                n+=1
        assert g.ends==newborn and not g.requests and len(g.landings)==3
    print('PASS',n,'post-hatch small actor updates with six boss action changes. Simulated movement, damage and subsequent action records survive without further AI resets or relocation. No wake call for the roaming residents.')

def verify(old,new):
    assert list(new)==[NS,BOSS] and module(old[NS])==new[NS]
    delta={i for i,(x,y) in enumerate(zip(old[NS],new[NS])) if x!=y}
    allowed=set(range(160,192))
    for p,a,b in edits():allowed.update(range(p+256,p+256+len(b)))
    assert delta<=allowed and len(old[NS])==len(new[NS])
    new={**old,**new}
    check_surfaces(old[BOSS],new[BOSS])
    break_tests(new[NS],new[BOSS])
    esd=test_assets(old,new)
    lifetime(old,new)
    test_hatch(new[NS],new[BOSS],esd)
    edges(new[NS],new[BOSS],esd)
    test_visibility(new[NS],new[BOSS])
    test_size(new[NS],new[BOSS])
    regression(old[NS],new[NS],new[BOSS])

def check_surfaces(before,after):
    a,b=(read(d)[1] for d in (before,after))
    assert len(a)==len(b)==672
    assert [i for i in range(len(a)) if a[i]!=b[i]]==[0,1,3,5,6,7]
    assert [x[1] for x in a]==[x[1] for x in b]
    assert len({(n,k) for n,k,d in a})==len({(n,k) for n,k,d in b})
    model=b[6][2]
    assert up('<4f',model,64)==(0.,0.,0.,2816.)
    original=bytearray(a[6][2])
    original[64:80]=model[64:80]
    groups={}
    for j in range(37):
        p=up('<I',model,48)[0]+48*j
        mode,n,x,y=up('<HHII',model,p)
        if j in (7,8,16,25,29):original[p+8]&=254
        if y&1:
            assert mode==0xefff
            groups.setdefault(x&4095,[]).append((x>>12)&4095)
    assert bytes(original)==model
    assert groups=={1:[1],3:[3],6:[1],8:[3],11:[1],13:[3],16:[0]*7,17:[1]*7}
    visible=lambda z:xf.parse(z[7][2])['mPartsVisibleGroupList']['mpArray']
    assert len(visible(b))==7 and visible(b)[1:]==visible(a)[1:]
    def bits(row):
        return {v['パーツ番号']:v['描画'] for v in row['mPartsVisibleInfo']['mpArray']}
    assert bits(visible(b)[0])=={17:1,16:0,100:0,1:1,3:0,6:1,8:0,11:1,13:0}
    for i,g in enumerate((1,6,11)):
        assert bits(visible(b)[i+1])[g]==bits(visible(b)[i+4])[g+2]==1
        assert bits(visible(b)[i+1])[g+2]==bits(visible(b)[i+4])[g]==0
    print('PASS 20 enabled solid meshes. No active alpha overlay. Explicit intact head, chest and tail at spawn. Original repair and break rows retained.')
    m=b[5][2]
    backup=bytearray(m)
    for i in (0,1,3):
        p=up('<I',m,20)[0]+76*i+12
        assert m[p:p+64].rstrip(b'\0')==b[i][0].encode()
        backup[p:p+64]=a[5][2][p:p+64]
        old=a[i][2];new=b[i][2]
        assert old[:64]==new[:64] and len(old)==len(new)==1400384
        ends=[*up('<11I',new,20),len(new)-64]
        assert ends[0]==0 and all(a1<a2 and not (a1|a2)%16 for a1,a2 in zip(ends,ends[1:]))
        for k in range(16):
            col=new[64+k::16]
            if k<8:assert col==bytes([255 if k<2 else 0])*len(col)
            else:assert col==old[64+k::16]
    assert bytes(backup)==a[5][2]
    for j,tex in ((0,4),(2,1),(5,2)):
        record=up('<15I',m,up('<I',m,24)[0]+j*60)
        assert record[3:6]==(0x62b2d186,0xb81391b9,0x108cf1c2) and record[7]==0x8c800000
        props={t:v for _,v,t in [up('<3I',m,record[13]+12*i) for i in range(record[6]&4095)]}
        assert (props[0xcd06f371],props[0x22660374],props[0xed1b385])==(tex,3,5)
    print('PASS All 33 texture levels fully opaque, including block padding. Every RGB block, normal map, specular map and material animation preserved.')
    print('PASS 666 of 672 Gigginox archive entries unchanged including motions, attack effects, collision, hitzones, damage settings, sounds and rewards.')

def break_tests(data,boss):
    from itertools import product
    g=Hunt(data,boss)
    n=0
    for head,chest,tail in product((0,1,2,3,14,255),repeat=3):
        out=0
        for count,p,ok,scar in ((head,0x404,2,8),(chest,0x3bc,64,256),(tail,0x410,2048,8192)):
            g.cpu.mem_write(REC+p,bytes([count]))
            out|=scar if 2<=count<=14 else ok
        for stage,late in product((0,1), (False,True)):
            # Force the opposite surface mask and completely missing or
            # duplicated bodies. The late pass gets its own stale input.
            for start in (0,0xffffffff,0x294a^out):
                b=g.frame(late,stage,bits=start)
                assert b&0x294a==out and b&0x30000==0x20000
                assert b&~0x3294b==start&~0x3294b
                g.confirm(bool(stage))
                n+=1
    print(f'PASS {n:,} ARM break-state checks across early and late passes, normal and enraged skins, stale masks, all eight damage combinations, flinches below threshold, maximum counts and invalid sentinels.')
