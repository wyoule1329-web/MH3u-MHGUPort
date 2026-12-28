"""Test the v14 skin controller in an ARM CPU with synthetic MHGU objects and API calls."""
import struct
from struct import unpack_from as up, pack
from zlib import crc32, decompress
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
import hashlib
from arm import digest
LOG12=b'Gigginox v12 albedo %u, rage %u\0'

def layout(archive):
    assert up('<4sHH', archive) == (b'ARC\0',17,672)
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
    assert nmat==6
    assert [table[i][0] for i in range(6)] == [1,3,50,6,7,8]
    assert (table[0][1],table[1][1]) == (entry(0)[0],entry(3)[0])
    assert digest(entry(0)[1])!=digest(entry(3)[1])
    groups = {}
    for i in range(nmesh):
        at = meshes+48*i
        mode, n, d0, d1 = up('<HHII',model,at)
        assert (d0>>12)&4095!=5
        if mode==0xefff and d1&1:
            groups.setdefault(d0&4095,[]).append(((d0>>12)&4095,n,model[at+8:at+38]))
    assert len(groups[17])==len(groups[16])==7
    for (i,n,raw),(j,n2,raw2) in zip(groups[17],groups[16]):
        assert (i,j,n,raw)==(1,0,n2,raw2)
    assert all(groups[k][0][0]==3 for k in [3,8,13])
    print('PASS All seven pairs of Gigginox body meshes, both base texture bindings and the separate fracture material.')
    return table

ROOT, RAM, MAIN = 0x100000, 0x400000, 0x600000
SP, A, REC, MATS, VT = [RAM+x for x in (0x8000,0x12000,0x24000,0x30000,0x31000)]
MASK=0x30001|0x294a
Q=11162
class Game:
    def __init__(self,binary,table,clips):
        self.clips=clips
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
        for addr in [MAIN+0x8172c,MAIN+0x890ae8,MAIN+0xb04a90,MAIN+0xb04c0c,MAIN+0xb0bb0c,MAIN+0xb0cab0,ROOT+0xec2c]:
            c.hook_add(UC_HOOK_CODE,self.api,begin=addr,end=addr)
        self.load()
        c.mem_write(MAIN+0x4971c,bytes.fromhex("0000a0e31eff2fe1"))  # local player outside the area unless explicitly placed
    def load(self):
        self.w(A+0xf8,MATS)
        self.w(A+0xfc,6)
        for i,x in enumerate(self.objects):
            self.w(MATS+4*i,x)
            self.w(x,VT)
            self.w(x+0x74,x+0x80 if i in (1,2) else 0)
            for layer in range(4):
                self.w(x+0x50+layer*8,65535)
                self.w(x+0x54+layer*8,0)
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
        elif addr==MAIN+0xb0bb0c:
            assert a-0x80 in self.objects
            raw=bytes(c.mem_read(b,4))
            assert raw[-1]==0
            key=crc32(raw[:-1])^0xffffffff
            result=0xffffffff
            if a-0x80==self.objects[1]:
                result=next((j for j,x in enumerate(self.clips) if x[0]==key),0xffffffff)
        elif addr==MAIN+0xb0cab0:
            assert a==self.objects[1] and b==3 and 0<=i<len(self.clips)
            self.w(a+0x50+8*b,i)
            self.w(a+0x54+8*b,0)
        else:
            assert addr==ROOT+0xec2c and bytes(c.mem_read(a,len(LOG12)))==LOG12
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
        targeted=(posted or q) in (11162,11163) and actor in (3,3075,3331) and valid
        if not targeted:
            assert before==after and arr==bytes(c.mem_read(MATS,24)) and not self.calls
        else:
            assert before[:12]==after[:12] and before[16:0x110]==after[16:0x110] and before[0x114:]==after[0x114:]
            assert up("<I",after,12)[0] == (up("<I",before,12)[0] | getattr(self,"expected_draw",0))
            assert bytes(c.mem_read(MATS+8,16))==arr[8:]
            allowed=MASK
            assert not (self.u(A+0x110)^bits)&~allowed
            bits=self.u(A+0x110)
            assert (bits&0x30000) in (0x10000,0x20000)
            assert bool(bits&1)==bool(bits&0x20000)
        return self.u(A+0x110)
