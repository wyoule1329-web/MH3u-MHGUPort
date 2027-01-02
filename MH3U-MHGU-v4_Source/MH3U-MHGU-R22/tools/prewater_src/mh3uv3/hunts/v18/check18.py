"""Offline v18 QA. Run with the installed v17 tree and patch ZIP.
The actual ARM module runs under Unicorn. Native services are simulations.
"""
from patch18 import *
from unicorn import *
from unicorn.arm_const import *
from collections import Counter
import sys,struct
M=0x100000
A=0x400000
G=0x800000
ACT=A+0x20000
REC=ACT+0xc000
SP=A+0x10000
FR=A+0x12000
QUEST=A+0x14000
POST=A+0x16000
MGR=A+0x50000
PAR=A+0x60000
ROW=98
SHELL=M+0x250440
RAM=M+GSTATE
R0=UC_ARM_REG_R0
def fp(v):return u('<I',pack('<f',v))[0]
def rows(data):
    assert u('<4sH',data)==(b'ARC\0',17)
    for j in range(u('<H',data,6)[0]):
        n,t,cs,ds,off=u('<64sIIII',data,12+80*j)
        v=zlib.decompress(data[off:off+cs])
        assert len(v)==ds&0x1fffffff
        yield n.rstrip(b'\0').decode().replace(chr(92),'/'),t,v

class Lab:
    def __init__(self,data,abi=48):
        self.c=c=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        c.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A15)
        c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
        c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
        c.mem_map(M,0x300000)
        c.mem_map(A,0x300000)
        c.mem_map(G,0x2200000)
        for j in range(3):
            off,va,n=u('<3I',data,16+j*16)
            c.mem_write(M+va,data[off:off+n])
        tags=dict(struct.iter_unpack('<2I',c.mem_read(M+12+self.rd(M+16),88)))
        for a,t in struct.iter_unpack('<2I',c.mem_read(M+tags[17],tags[18])):
            assert t==23
            self.w(M+a,M+self.rd(M+a))
        self.w(M+0x1b1000,G)
        self.w(G+0x188ad90,QUEST)
        self.w(G+0x188ae38,POST)
        self.w(FR,ACT)
        self.w(FR+16,ACT)
        self.w(ACT+0x1428,REC)
        self.w(REC+0x370,1000)
        self.w(REC+0x2c0,1)
        self.w(ACT+0xb5f0,37)
        self.w(ACT+0x1054,4)
        self.w(G+0x1892550,MGR)
        self.w(G+0x1851fe0,A+0x70000)
        self.w(A+0x70000+4*7,ACT)
        self.w(G+0x2126a64,A+0x72000)
        self.w(A+0x72000,A+0x72080)
        self.w(A+0x72080+0x38,A+0x73000)
        self.w(SHELL+32,1)
        self.w(SHELL+12,ROW+1)
        self.w(SHELL+16,ROW+2)
        self.w(G+0x1763448+12*ROW+4,abi)
        self.w(G+0x17554e8+20,A+0x74000)
        self.w(G+0x17556a0+20,A+0x74100)
        self.w(MGR+28+ROW*4,0x12345678)
        self.w(MGR+28+(ROW+1)*4,0x1234)
        for p,cmd in [(M+0x32ad8,'mov r0,#17'),(M+0x178800,'mov r0,#18'),
                      (G+0x5ceb4,'ldr r0,[r0,r1,lsl #2]'),
                      (A+0x73000,'mov r0,r2'),(A+0x74000,'mov r0,#48'),
                      (A+0x74100,'mov r0,#64'),(G+0xc1708,'str r1,[r2]'),
                      (G+0x48c554,'pop {r4-r8,pc}'),(G+0x7dc2c,'mov r0,#0')]:
            c.mem_write(p,encode(p,cmd+';bx lr'))
        # Model the game's native request, including its <412 row bound.
        # Run entry, resource selection and cleanup through the real hooks.
        for p,v in [(0x1b16d8,0x48c500),(0x1b16dc,0x48c5ec),(0x1b16e0,0x48c554)]:
            self.w(M+p,G+v)
        c.mem_write(G+0x48c4f0,encode(G+0x48c4f0,
            f'push {{r4-r8,lr}};sub sp,sp,#8;mov r4,r0;b #{M+0x6d40}'))
        c.mem_write(G+0x48c500,encode(G+0x48c500,
            f'ldr r1,[r6,#4];cmp r1,#412;movhs r7,#0;bhs #{M+0x6dd0};b #{M+0x6d88}'))
        self.calls=[]
        self.rays=[]
        self.hatch=[]
        self.motion=0
        self.drop=set()
        self.alloc=True
        self.q(11294)
        for p in [G+0xb0a00,G+0x3f94a8,G+0x3faf28,G+0x48c5ec,M+0x170800,G+0x48c500]:
            c.hook_add(UC_HOOK_CODE,self.service,begin=p,end=p)
    def rd(self,p):return u('<I',self.c.mem_read(p,4))[0]
    def w(self,p,v):self.c.mem_write(p,pack('<I',v))
    def r(self,i):return self.c.reg_read(R0+i)
    def reg(self,i,v):self.c.reg_write(R0+i,v)
    def q(self,quest,post=0):
        self.w(QUEST+0xe0,quest)
        self.w(POST+0xd68,post)
    def service(self,c,pc,size,unused):
        if pc==G+0xb0a00:
            assert self.r(0)==ACT
            self.reg(0,self.motion)
        elif pc in [G+0x3f94a8,G+0x3faf28]:
            assert self.r(0)==(48 if pc==G+0x3f94a8 else 64)
            self.reg(0,PAR if self.alloc else 0)
        elif pc==G+0x48c500:
            self.calls.append((self.rd(self.r(6)+4),self.rd(self.r(6)+8)))
            return
        elif pc==G+0x48c5ec:
            p=self.r(6)
            kind=self.rd(p+8)
            assert self.rd(p+12)==ACT
            if kind in self.drop:
                self.drop.remove(kind)
                self.reg(7,0)
            else:
                self.rays.append((self.rd(p+4),kind,self.r(7)))
                self.reg(7,A+0x95000)
            c.reg_write(UC_ARM_REG_PC,M+0x6dd0)
            return
        elif pc==M+0x170800:
            self.hatch.append(self.r(0))
            return
        else:raise ValueError(pc)
        c.reg_write(UC_ARM_REG_PC,c.reg_read(UC_ARM_REG_LR))
    def call(self,addr,*args,stop=A+0x1000):
        c=self.c
        c.reg_write(UC_ARM_REG_LR,stop)
        c.reg_write(UC_ARM_REG_SP,SP)
        for j,v in enumerate(args):self.reg(j,v)
        try:c.emu_start(addr,stop,count=50000)
        except UcError:
            print('Failed at',hex(c.reg_read(UC_ARM_REG_PC)), 'LR',hex(c.reg_read(UC_ARM_REG_LR)))
            raise
        assert c.reg_read(UC_ARM_REG_PC)==stop and c.reg_read(UC_ARM_REG_SP)==SP
        return self.r(0)
    def step(self,m,f,serial=1,act=1):
        self.motion=m
        self.w(ACT+0x500,fp(f))
        self.w(ACT+0x73e0,7+256*act)
        self.w(ACT+0x73e8,serial)
        assert self.call(M+0x178c00,FR)==17
        assert self.rd(RAM+24)==0
    def request(self,k,row=ROW):
        self.w(PAR+4,row)
        self.w(PAR+8,k)
        self.w(PAR+12,ACT)
        return self.call(G+0x48c4f0,MGR,PAR,0,0)
    def resource(self,k):
        self.w(FR+8,0x30)
        self.w(FR+12,k)
        assert self.call(M+0x17a400,FR)==18
        return self.rd(FR+12)
    def name(self,k,yes):
        p=A+0x18000
        self.w(p,0)
        self.w(p+4,k)
        if yes:
            assert self.call(M+0x17fc00,p)==1 and self.rd(p)==301
        else:
            self.call(M+0x17fc00,p,stop=M+0x177500)
            assert not self.rd(p)

def tundra(data,old,root):
    x=Lab(data)
    prev=Lab(old)
    count=Counter()
    giggi=(root/ROOT/'arc/enemy/ems044_12.arc').read_bytes()
    assert digest(giggi)=='a9a435f0bf726d6439cf8535d32fcd147375febb291cc647c7d3594c5a9073d5'
    carvings=[v[26:30] for k,t,v in rows(giggi) if k.startswith('enemy/hagi/')]
    assert carvings==[pack('<BBH',100,1,539)]*5
    for q in TUNDRA:
        quest=root/ROOT/f'loc/arc/quest/q{q:07}.arc'
        x.q(q)
        prev.q(q)
        esds=[d for k,t,d in rows(quest.read_bytes()) if d[64:68]==b'ESD\0']
        assert esds
        for d in esds:
            for area,o in enumerate(u('<14I',d,8),1):
                if not o:continue
                for j in range(u('<H',d,o+8)[0]):
                    k=u('<H',d,o+10+36*j)[0]
                    val=0x35120000|k
                    if k!=0x102c:
                        assert x.resource(val)==prev.resource(val)
                        continue
                    count[q]+=1
                    assert x.resource(val)==0x35121c2c
                    x.name(k,True)
                    x.w(ACT+0xb5f0,k)
                    x.w(ACT+0x1054,area)
                    x.w(ACT+0x60,fp(.06))
                    x.w(ACT+0x7420,1)
                    x.step(0,0)
                    assert all(x.rd(ACT+p)==fp(.78125) for p in [96,100,104,0xc1ac])
                    assert x.rd(REC+0x1b0)==fp(1.)
    assert count=={11156:1,11157:7,11158:4,11162:18,11198:6,11297:3,11298:2}
    assert x.hatch==[ACT]*18
    for q in [*range(11150,11301),0,11369,2040212,2041714]:
        x.q(0,q)
        ok=q in TUNDRA
        assert x.resource(0x102c)==(0x1c2c if ok else 0x102c),q
        x.name(0x102c,ok)
        x.name(0x1c2c,ok)
        x.name(0x1022,False)
    for q,kind,hp,area in [(11294,0x102c,300,4),(11158,0x1022,300,4),
                            (11158,0x102c,0,8),(11158,0x102c,300,10)]:
        x.q(q)
        x.w(ACT+0xb5f0,kind)
        x.w(ACT+0x1054,area)
        x.w(REC+0x370,hp)
        x.w(ACT+96,fp(1.))
        x.step(0,0)
        assert x.rd(ACT+96)==fp(1.)
    print('All 11 Tundra quests passed. Giggi entries by quest including reserves',dict(count))
    print('Checked resource and name selection, size, area 8, five carve tables and 18 existing hatch-controller entries.')

def warm(x,abi):
    # Run the module's actual row discovery and cache initialization
    # using simulated GU registry entries and service endpoints.
    x.c.mem_write(SHELL,bytes(56))
    ids=[411,11,210,ROW,ROW+1,23,146,67]
    for j,i in enumerate(ids):
        fid=0x8940+j
        x.w(G+0x1763448+i*12+8,fid)
        x.w(G+0x1763448+i*12+4,abi if i==ROW else 0x600+j)
        x.w(G+0x15a0ce0+fid*8,x.rd(M+0x181d80+j*16+4))
        x.w(G+0x15a0ce0+fid*8+4,0x4aa69872)
    x.w(MGR+28+ROW*4,0)
    x.w(MGR+28+(ROW+1)*4,0)
    for p,cmd in [(G+0x152960,'mov r0,r1'),(G+0x48c388,'add r1,r0,r2,lsl #2;str r2,[r1,#28]')]:
        x.c.mem_write(p,encode(p,cmd+';bx lr'))
    x.call(M+0x181700,FR,0,stop=M+0x2deb0)
    assert [x.rd(SHELL+4*i) for i in range(8)]==[i+1 for i in ids]
    assert x.rd(SHELL+32)==1
    assert [x.rd(MGR+28+i*4) for i in (ROW,ROW+1)]==[ROW,ROW+1]
    x.w(MGR+28+ROW*4,0x12345678)
    x.w(MGR+28+(ROW+1)*4,0x1234)

def release_events(db):
    # em037 motion-event metadata. Only the joint-142 releases are flicks.
    ms=db['sound/call/em/em037',0x10ebe843]
    events=[]
    for j in range(u('<H',ms,8)[0]):
        key,p=u('<II',ms,1040+8*j)
        if not 2000<=key<3000:continue
        for i in range(u('<H',ms,p+4)[0]):
            frame,ofs=u('<II',ms,p+16+8*i)
            pos=p+8+ofs
            if pos+20<=len(ms) and u('<H',ms,pos)[0]==355:
                idx,joint=u('<HH',ms,pos+16)
                if idx==50:events.append((key,frame,joint))
    assert events==[(2008,42,142),(2021,117,143),(2022,175,142)]
    return [(0x200+key-2000,f)for key,f,j in events if j==142]

def green(data,root):
    arc=(root/ROOT/'arc/enemy/em037_12.arc').read_bytes()
    assert digest(arc)=='3b3aec32c0c8b6dd41f0a83652411e542374d44a1c9484921135a71cffd5f7f4'
    db={(k,t):b for k,t,b in rows(arc)}
    for i,angle in enumerate([-20,0,20,-40,-20,0,20,40]):
        path=f'shell/em/em037_12_shell00/em037_12_00_sh{i:03}'
        v=db[path,0x496f8f22]
        assert db[path.replace('_12','_00'),0x496f8f22]==v
        assert u('<I',v,20)==(143,) and u('<f',v,56)==(angle,)
    for abi in [48,64]:
        x=Lab(data,abi)
        warm(x,abi)
        for slot in range(256):
            if slot in (8,22):continue
            for t in (42,74,117,175):
                x.step(0x200+slot,t,slot)
        assert x.calls==[]
        for kind in range(24):
            assert x.request(kind)==0 and x.calls[-1]==(412,kind)
        assert x.rays==[]
        for mot,f in release_events(db):
            for rage,start,end in [(0,0,3),(1,3,8),(2,0,3)]:
                x.w(REC+0x518,rage)
                x.rays.clear()
                x.step(mot,f-0.1)
                assert not x.rays
                x.step(mot,f+0.5,7,23)
                x.step(mot,f+1,8,1)
                x.step(mot,f+7.9,9,1)
                assert x.rays==[(ROW,i,0x34b09af0) for i in range(start,end)],x.rays
                assert x.rd(MGR+28+4*ROW)==0x12345678
                if abi==64:assert x.rd(PAR+16)==143
                x.step(mot,f+8)
        x.rays.clear()
        x.w(REC+0x518,1)
        x.alloc=False
        x.step(0x208,42)
        assert not x.rays
        x.alloc=True
        x.drop={4,7}
        x.step(0x208,43)
        assert [k for _,k,_ in x.rays]==[3,5,6]
        x.w(REC+0x518,0)
        x.step(0x208,44)
        x.step(0x208,45)
        assert [k for _,k,_ in x.rays]==[3,5,6,4,7]
        x.rays.clear()
        x.step(0x208,10)
        x.w(G+0x1892550,0)
        x.step(0x208,42)
        x.w(G+0x1892550,MGR)
        x.step(0x208,44)
        assert [k for _,k,_ in x.rays]==[0,1,2]
        x.step(0x208,60)
        x.rays.clear()
        for p,bad,ok in [(REC+0x2c0,3,1),(REC+0x370,0,4000),(ACT+0xb5f0,45,37)]:
            x.w(p,bad)
            x.step(0x208,42)
            x.w(p,ok)
        assert not x.rays
        assert x.request(1,ROW+1) and x.rays==[(ROW+1,1,0x9e2173e3)]
        for q,h in [(11216,0x12345678),(11369,0x1ef8d780),(11340,0x12345678)]:
            x.q(q)
            x.rays.clear()
            x.step(0x208,42)
            assert not x.rays
            assert x.request(0) and x.rays==[(ROW,0,h)],x.rays
        print('Green',abi,'byte request tests passed for both release cues, all 254 other bank-2 slots, retries, native filtering, family 01, regular and Lucent controls.')
def verify(root,path):
    d=make(root)
    with ZipFile(path) as z:
        assert not z.testzip() and z.namelist()==list(d)
        assert {k:z.read(k) for k in d}==d
    a=list(rows((root/ARC).read_bytes()))
    b=list(rows(d[ARC]))
    assert b[:-1]==a[:-1] and b[-1][:2]==a[-1][:2] and b[-1][2]==d[EXT]
    assert [j for j in range(369) if a[-1][2][j]!=d[EXT][j]]==[18] and d[EXT][18]==13
    print('Verified ZIP, rebuilt output, module segment hashes, both G3 headers and 18 unchanged White Squall archive members.')
    tundra(d[NS],(root/NS).read_bytes(),root)
    green(d[NS],root)
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    verify(*map(Path,sys.argv[1:]))
