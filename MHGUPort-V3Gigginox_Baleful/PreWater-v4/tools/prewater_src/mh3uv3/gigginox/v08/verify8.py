"""Test the v8 NSO in an ARM CPU with synthetic MHGU objects and API calls."""
import struct
from struct import unpack_from as up, pack
from zlib import crc32, decompress
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
from rage8 import *

def layout(archive):
    assert digest(archive) == V7[BOSS]
    assert up('<4sHH', archive) == (b'ARC\0',17,671)
    def entry(i):
        key, kind, size, raw, at = up('<64s4I',archive,12+i*80)
        b = decompress(archive[at:at+size])
        assert len(b) == raw & 0x1fffffff
        return key.rstrip(b'\0'), b
    mat, model = entry(5)[1],entry(6)[1]
    assert up('<4sH',model) == (b'MOD\0',0xd4)
    nmesh,nmat = up('<HH',model,8)
    names,meshes = up('<II',model,44)
    count,nt,_,tp,ep = up('<5I',mat,8)
    entries = [up('<15I',mat,ep+i*60) for i in range(count)]
    table = {}
    for i in range(nmat):
        name = model[names+i*128:names+(i+1)*128].split(b'\0')[0]
        e, = [e for e in entries if e[1] == crc32(name)^0xffffffff]
        p = e[13]
        tex, = [up('<I',mat,p+12*j+4)[0] for j in range(e[6]&4095)
                if up('<I',mat,p+12*j+8)[0] == 0xcd06f371]
        assert 1<=tex<=nt
        at = tp+76*(tex-1)+12
        table[i] = ((e[6]>>21)&255,mat[at:at+64].split(b'\0')[0])
    assert [table[i][0] for i in range(6)] == [1,3,50,6,7,8]
    assert (table[0][1],table[1][1]) == (entry(0)[0],entry(3)[0])
    assert digest(entry(0)[1])!=digest(entry(3)[1])
    groups = {}
    for i in range(nmesh):
        at = meshes+48*i
        mode, n, d0, d1 = up('<HHII',model,at)
        if mode==0xefff and d1&1:
            groups.setdefault(d0&4095,[]).append(((d0>>12)&4095,n,model[at+8:at+38]))
    assert len(groups[0])==len(groups[16])==7
    for (i,n,raw),(j,n2,raw2) in zip(groups[0],groups[16]):
        assert (i,j,n,raw)==(1,0,n2,raw2)
    assert all(groups[k][0][0]==3 for k in [3,8,13])
    print('PASS v7 enemy archive, all seven pairs of body meshes, normal and dark MH3U bindings, and separate fracture material.')
    return table

ROOT, RAM, MAIN = 0x100000, 0x400000, 0x600000
SP, A, REC, MATS, VT = [RAM+x for x in (0x8000,0x12000,0x24000,0x30000,0x31000)]
MASK=0x10001
Q=11162
class Game:
    def __init__(self,binary,table):
        self.table=table
        self.swaps=[]
        self.calls=[]
        self.objects=[RAM+0x32000+0x100*i for i in range(6)]
        c=self.cpu=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        for addr,sz in [(ROOT,0x300000),(RAM,0x100000),(MAIN,0x1900000)]:
            c.mem_map(addr,sz)
        for i in range(3):
            off,p,size=up('<3I',binary,16+16*i)
            b=binary[off:off+size]
            assert hashlib.sha256(b).digest()==binary[160+32*i:192+32*i]
            c.mem_write(ROOT+p,b)
        c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
        c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
        for p,v in [(ROOT+0x1bd454,ROOT+0x1b1000),(ROOT+0x1b1000,MAIN),
                    (MAIN+0x188ad90,RAM+0xa000),(MAIN+0x188ae38,RAM+0xb000),
                    (VT+0x18,MAIN+0xb04c0c),(REC+0x510,9999)]:
            self.w(p,v)
        for addr in [MAIN+0x8172c,MAIN+0x890ae8,MAIN+0xb04a90,MAIN+0xb04c0c,ROOT+0xec2c]:
            c.hook_add(UC_HOOK_CODE,self.api,begin=addr,end=addr)
        self.load()
    def load(self):
        self.w(A+0xf8,MATS)
        self.w(A+0xfc,6)
        for i,x in enumerate(self.objects):
            self.w(MATS+4*i,x)
            self.w(x,VT)
            self.w(x+8,1)
            self.w(x+0x18,(self.table[i][0]<<22)|0x80000765)
    def w(self,addr,v):
        self.cpu.mem_write(addr,pack('<I',v))
    def u(self,addr):
        return up('<I',self.cpu.mem_read(addr,4))[0]
    def api(self,c,addr,sz,data):
        a,b,i=[c.reg_read(UC_ARM_REG_R0+j) for j in range(3)]
        assert c.reg_read(UC_ARM_REG_SP)%8==0
        self.calls.append(addr)
        result=0x9999
        def ref(x,delta):
            assert x in self.objects[:2]
            v=self.u(x+8)+delta
            # Neither pointer may become unowned, even transiently.
            assert 1<=v<=2
            self.w(x+8,v)
        if addr==MAIN+0x8172c:
            assert a==A
            result=int(self.u(REC+0x518)&255==1)
        elif addr==MAIN+0xb04a90:
            ref(a,1)
        elif addr==MAIN+0xb04c0c:
            ref(a,-1)
        elif addr==MAIN+0x890ae8:
            assert a==A and i in (0,1)
            p=self.u(a+0xf8)+4*i
            assert self.u(p)!=b
            ref(self.u(p),-1)
            self.w(p,b)
            ref(b,1)
        else:
            assert addr==ROOT+0xec2c and bytes(c.mem_read(a,len(LOG)))==LOG
            assert b in (1,3) and i==self.u(REC+0x518)&255
            self.swaps.append(b)
        for j in [1,2,3,12]:
            c.reg_write(UC_ARM_REG_R0+j,0x53101100+j)
        c.reg_write(UC_ARM_REG_R0,result)
        c.reg_write(UC_ARM_REG_PC,c.reg_read(UC_ARM_REG_LR))
    def frame(self,late,state,timer=0,actor=3,q=Q,posted=0,bits=0x0843,hp=5000,valid=True):
        c=self.cpu
        self.calls.clear()
        for p,v in [(A+0xb5f0,actor),(A+0x1428,REC if valid else 0),
                    (RAM+0xa0e0,q),(RAM+0xbd68,posted),(REC+0x370,hp),
                    (REC+0x518,state),(A+0x110,bits)]:
            self.w(p,v)
        c.mem_write(REC+0x514,pack('<f',timer))
        regs=[UC_ARM_REG_R0+i for i in range(13)]+[UC_ARM_REG_SP,UC_ARM_REG_LR]
        for i,r in enumerate(regs): c.reg_write(r,27+i)
        c.reg_write(UC_ARM_REG_R4 if late else UC_ARM_REG_R0,A)
        c.reg_write(UC_ARM_REG_SP,SP)
        c.reg_write(UC_ARM_REG_LR,RAM+0x5060)
        start,end=(0x119424,0x82f0) if late else (0x10d7d8,0x4990)
        # Red Khezu has an independent PreWater AI handler following
        # the early hook. Stop at the handoff before that handler runs.
        red_handoff=actor==0x103 and not late
        if red_handoff:
            end=0xb973c
            h=c.hook_add(UC_HOOK_CODE,lambda cpu,*args: cpu.emu_stop(),begin=ROOT+end,end=ROOT+end)
        regs0=[c.reg_read(r) for r in regs]
        before=bytes(c.mem_read(A,0xb630))
        arr=bytes(c.mem_read(MATS,24))
        c.emu_start(ROOT+start,ROOT+end,count=15000)
        assert c.reg_read(UC_ARM_REG_PC)==ROOT+end
        if red_handoff:
            c.hook_del(h)
            assert c.reg_read(UC_ARM_REG_R0)==SP-32
            assert self.u(SP-32)==A and c.reg_read(UC_ARM_REG_LR)==ROOT+0x4980
        else:
            assert regs0==[c.reg_read(r) for r in regs]
        after=bytes(c.mem_read(A,0xb630))
        targeted=(posted or q)==Q and actor in (3,3075) and valid
        if not targeted:
            assert before==after and arr==bytes(c.mem_read(MATS,24)) and not self.calls
        else:
            assert before[:0x110]==after[:0x110] and before[0x114:]==after[0x114:]
            assert bytes(c.mem_read(MATS+8,16))==arr[8:]
            allowed=MASK|(0 if late else 0x2108)
            assert not (self.u(A+0x110)^bits)&~allowed
        return self.u(A+0x110)
    def check(self,dark,changed):
        assert self.u(A+0x110)&MASK==1
        assert self.u(MATS+4)==self.objects[0 if dark else 1]
        assert self.u(MATS)==self.objects[1 if dark else 0]
        assert all(self.u(obj+8)==1 for obj in self.objects)
        trace=[MAIN+0x8172c]
        if changed:
            trace.extend([MAIN+0xb04a90,MAIN+0x890ae8,MAIN+0x890ae8,MAIN+0xb04c0c,ROOT+0xec2c])
            assert self.swaps[-1]==(1 if dark else 3)
        assert self.calls==trace

def verify(old,new,boss):
    assert len(old)==len(new)
    for i,(a,b) in enumerate(zip(old,new)):
        if a!=b:
            x=i-256
            assert 160<=i<192 or EARLY<=x<EARLY+28 or LATE<=x<LATE+28 or START<=x<START+len(routine())
    assert new==patch(old)
    table=layout(boss)
    print('PASS Module length, segment hashes and allowed edit ranges.')
    v7=Game(old,table)
    for late in [False,True]:
        assert v7.frame(late,1)&MASK==0x10000
        assert v7.u(MATS+4)==v7.objects[1]
    g=Game(new,table)
    total=0
    for actor in (3,3075):
        for q,posted in [(Q,0),(0,Q),(Q,Q),(11159,Q)]:
            for order in [(False,),(True,),(False,True)]:
                g.load()
                dark=False
                for state,timer,hp,want in [
                    (0,0,8000,False),(0,900,7890,True),(1,899,7888,True),
                    (1,0,7000,True),(0,0,7000,False),(1,0,4800,True),
                    (2,8,3500,False),(0,-1,3300,False),(0,float('nan'),3000,False),
                    (0,float('inf'),2900,False),(0,36000,2800,False),
                    (1,2100,2600,True),(1,2000,0,False),(0,0,0,False)]:
                    for start in (1,0x10000,0x10001,0,0xffffffff,0x0843):
                        for late in order:
                            g.frame(late,state,timer,actor,q,posted,start,hp)
                            g.check(want,want!=dark)
                            dark=want
                            total+=1
    print('PASS',total,'ARM calls via the early and late entry points. Tested rage, recovery, repeated updates, timer boundaries, group resets and zero HP. No extra swaps or unbalanced material references.')
    g.load()
    for late in [False,True]:
        g.frame(late,1)
        g.check(True,True)
        g.load()
    for n in range(50):
        for dark in (True,False):
            for late in (False,True):
                g.frame(late,int(dark))
                g.check(dark,not late)
    print('PASS Reload during rage and 50 additional full rage cycles. The visible slot switches back on recovery.')
    count=0
    for late in [False,True]:
        for actor in [3,3075,259,44,4140,0]:
            for q,posted in [(11159,0),(11208,0),(Q,11208),(Q,0),(0,Q),(0,0)]:
                for state in (0,1,2):
                    if (posted or q)==Q and actor in (3,3075): continue
                    g.frame(late,state,330,actor,q,posted)
                    count+=1
        g.frame(late,1,valid=False)
        for field in (A+0xf8,A+0xfc,MATS,MATS+4,g.objects[0]+0x18,g.objects[1]+0x18):
            g.load()
            g.w(field,0)
            assert g.frame(late,1)&MASK==0x10000 and not g.calls
        g.load()
    print('PASS',count,'control calls with unrelated actors, quests and posted overrides. Missing records, unloaded models and unexpected materials skip the material API.')
