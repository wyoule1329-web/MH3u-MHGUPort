"""Replay regular hatch sequences with a stale Baleful posting and check the reciprocal electric bursts."""
from battlecheck import *
from pathlib import Path
from isolate import MODULE, REG, BAL
from hashlib import sha256
CTX=0x251f00
class Stale(Battle):
    def run(self,mot,t,prev=None,**kw):
        return super().run(mot,t,prev,q=11162,posted=11163,**kw)
    def late(self,s,q=Q,post=11163):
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

def dispatch(g,s,q=Q,posted=11163):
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
    g=Stale(data,boss)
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

if __name__=='__main__':
    import sys
    root=Path('Patch')
    ns=(root/MODULE).read_bytes()
    q=Path(sys.argv[1]).read_bytes()
    assert sha256(q).hexdigest()=='4d416cb194f45f3e4a7f160cbd64fef94dbf10521de2caffcde6cf8a8b717767'
    reg.DATA=0x178f40
    test_hatch(ns,(root/REG).read_bytes(),entries(q))
    reg.DATA=0x173200
    g=Battle(ns,(root/BAL).read_bytes())
    for move,fire in ((0x20c,160),(0x401,144)):
        g.reset(6)
        g.attacks.clear()
        for tick in [0,fire-1,fire,fire,fire+25,fire+30,210,219,234]:
            g.run(move,tick,q=11163,posted=11162,state=int(tick>=fire))
            assert not g.landings and not g.requests and not g.lookups
        assert g.attacks==[(move,fire,0,30,60,2,20)]
        assert g.copied[-1][1][12]==65 and g.copied[-1][1][18]==0
    print('PASS Baleful with a stale regular posting. Both electric sac moves trigger one timed electric attack each, with no Giggi activations.')
