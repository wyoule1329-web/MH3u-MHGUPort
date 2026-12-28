"""Execute the new code and selected original handlers in Unicorn. No game executable needed."""
from pathlib import Path
import struct, sys, zipfile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP
from runtime import Q,CTX,extend,asm
from port import ROOT
M=0x04000000
G=M-0x2715000
A=0x08000000
R=A+0x1000
ACT=A+0x10000
REC=A+0x20000
END=M+0x240000
TABLE=A+0x40000
MGR=A+0x30000

class Sim:
    def __init__(self,b):
        self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        u.mem_map(M,0x300000)
        u.mem_map(G,0x2000000)
        u.mem_map(A,0x200000)
        for i in range(3):
            off,va,n=struct.unpack_from('<III',b,16+i*16)
            u.mem_write(M+va,b[off:off+n])
        # Apply R_ARM_RELATIVE as the module loader does.
        for a in range(M+0x1a9e98,M+0x1a9e98+0x67f0,8):
            assert self.get(a+4)==23
            p=M+self.get(a)
            self.put(p,(M+self.get(p))&0xffffffff)
        assert self.get(M+0x1b1000)==G
        self.put(G+0x188ad90,MGR)
        self.put(ACT+0x1428,REC)
        self.put(ACT+0xb5f0,37)
        self.put(REC+0x2c0,2)
        # Stand in for logging, file existence, and GU allocation. Let the
        # actual quest appender, ID lookup, stage descriptor and path code run.
        for p in [0xfa9c,0x101c0,0xfed0]:
            self.stub(M+p,'mov r0,#1')
        for p in [0xec2c,0x2deb0,0x32ad8,0x151fb4,0x150868]:
            self.stub(M+p,'mov r0,#0')
        for p in (0x37a654,0x37a684,0x37a628):self.stub(G+p,'nop')
        self.stub(G+0x37a5ec,'movw r0,#0\n movt r0,#0x0808')

    def put(self,addr,val):self.u.mem_write(addr,struct.pack('<I',val))
    def get(self,addr):return int.from_bytes(self.u.mem_read(addr,4),'little')
    def stub(self,ptr,code):self.u.mem_write(ptr,asm(ptr,code+'\n bx lr'))
    def call(self,fn,r0=R):
        u=self.u
        u.reg_write(UC_ARM_REG_SP,A+0x1f0000)
        u.reg_write(UC_ARM_REG_LR,END)
        u.reg_write(UC_ARM_REG_R0,r0)
        try:u.emu_start(M+fn,END,count=1000000)
        except Exception:
            print('Failure at',hex(u.reg_read(UC_ARM_REG_PC)-M))
            raise
        assert u.reg_read(UC_ARM_REG_PC)==END
        assert u.reg_read(UC_ARM_REG_SP)==A+0x1f0000
        return u.reg_read(UC_ARM_REG_R0)
    def table(self):
        self.put(R+16,TABLE)
        self.put(TABLE+0x64,2)
        self.put(TABLE+0x6c,TABLE+0x2008)
        self.put(TABLE+0x200c,51)
        self.put(TABLE+0x2018,52)
        def getrows():
            p=self.get(TABLE+0x6c)
            return [(self.get(p+12*i+4),self.get(p+12*i+8)) for i in range(self.get(TABLE+0x64))]
        self.call(0x11784)
        rows=getrows()
        self.call(0x11784)
        assert rows==getrows()
        return rows

def test(raw,patched=None):
    old=Sim(raw).table()
    s=Sim(patched or extend(raw))
    rows=s.table()
    assert rows==old+[(Q,0x10000)] and Q not in [i for i,_ in old]
    print('Quest list retained all',len(old)-2,'existing appended rows and added exactly one. Repeated parse stable.')
    for q,kind,src,dest in [(Q,48,37,0x225),(Q,48,0x425,0x425),(Q,48,0x10025,0x10225),
                            (Q,54,18,39),(11153,54,18,34),(Q,56,18,39),(Q,58,18,39),(Q,49,18,39),(Q,55,18,39),
                            (11153,58,18,34),(11153,48,37,37),(11299,48,37,37),(0,48,37,37),
                            (11216,58,23,23),(11216,48,37,37),(11156,58,3,38)]:
        s.put(MGR+0xe0,q)
        s.put(R+8,kind)
        s.put(R+12,src)
        s.call(0x178800)
        assert s.get(R+12)==dest,(q,kind,src,s.get(R+12),dest)
    print('16 path checks passed, including Tower Summit, Tundra, Ivory and both stock Nargacugas.')
    from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for qid in (Q,11153,11216):
        for area in (0,1):
            s.put(MGR+0xe0,qid)
            s.put(R,TABLE)
            s.put(R+16,ACT)
            s.put(ACT+0x94,18)
            s.put(ACT+0x98,area)
            s.call(0x179800)
            actual=struct.unpack('<fhh',s.u.mem_read(s.get(R)+44,8))
            expected=(0.,0,0) if qid==11216 else (1.25,0,0) if patched and qid==Q else (3.,44,-6) if area==0 else (1.25,0,0) if qid==Q else (1.8,-8,0)
            assert (round(actual[0],3),*actual[1:])==expected
    print('All six minimap routes verified with original map-record handler.')
    s.stub(G+0x50b64,'mov r0,#32')
    for q,idx in [(Q,288),(11216,32),(0,32)]:
        s.put(MGR+0xe0,q)
        s.put(R+4,37)
        s.call(0x179000)
        assert s.get(R)==idx,(q,s.get(R))
    for q,idx in [(Q,130),(11153,125),(0,11)]:
        s.put(R,11)
        s.put(R+20,A)
        s.put(A+8,q)
        s.put(A+16,18)
        s.call(0x158854)
        assert s.get(R)==idx,(q,s.get(R))
    print('Quest-specific name and original name routes passed.')
    for val in (0,1):
        v=Sim(patched or extend(raw))
        v.stub(G+0x3b2174,f'movw r2,#11405\n cmp r1,r2\n movne r0,#17\n moveq r0,#{val}')
        v.put(R+4,A)
        v.put(R+8,Q)
        assert v.call(0x178200)==1 and v.get(A)==val
    s.put(R,113)
    s.put(R+16,69)
    s.call(0x178e00)
    assert s.get(R+8)==99
    print('G4 unlock and award calculations passed with a simulated GU gate.')
    s.put(R,ACT)
    s.put(R+16,ACT)
    s.put(REC+0x370,6000)
    s.put(MGR+0xe0,Q)
    original=0x8001fb93,0x32
    masked=0x80000000,0x02
    def groups():return s.get(ACT+0x110),s.get(ACT+0x11c)
    def putgroups(pair):
        s.put(ACT+0x110,pair[0])
        s.put(ACT+0x11c,pair[1])
    putgroups(original)
    checks=0
    def tick(cat,num,serial,hidden):
        nonlocal checks
        old=groups()
        s.put(ACT+0x73e0,cat|(num<<8))
        s.put(ACT+0x73e8,serial)
        s.call(0x178a00)
        assert groups()==old
        for _ in range(3):
            s.call(0x178c00)
            assert groups()==(masked if hidden else original),(cat,num,serial,groups(),hidden)
            checks+=1
    for cat in (2,7):
        for num in range(128):
            tick(10,0,0,False)
            tick(cat,num,1,False)
            trigger=cat==2 and (13<=num<=16 or 20<=num<=27 or 34<=num<=38 or 43<=num<=51 or 56<=num<=59 or 62<=num<=73) or cat==7 and 27<=num<=30
            assert s.get(M+CTX+12)==int(trigger),(cat,num)
    for q,actor,alert in [(11216,37,1),(Q,0x425,2),(Q,37,0)]:
        s.put(MGR+0xe0,q)
        s.put(ACT+0xb5f0,actor)
        s.put(REC+0x2c0,alert)
        for i in range(125):tick(2,62,1,False)
    s.put(REC+0x2c0,2)
    for rage,limit in [(0,100),(1,83),(2,100)]:
        tick(10,0,0,False)
        s.put(REC+0x518,rage)
        for i in range(1,131):
            if i==49:putgroups(original)
            cat,num=[(2,58),(2,2),(7,27),(1,1),(2,34),(7,110)][min(5,(i-1)//14)]
            tick(cat,num,(i-1)//14,25<=i<=limit)
    for reason in ('quest','death','knockdown','lost'):
        for i in range(1,42):tick(7,27,65535,i>=25)
        if reason=='quest':s.put(MGR+0xe0,0)
        if reason=='death':s.put(REC+0x370,0)
        if reason=='lost':s.put(REC+0x2c0,0)
        tick(10 if reason=='knockdown' else 7,27,0,False)
        s.put(MGR+0xe0,Q)
        s.put(REC+0x370,6000)
        s.put(REC+0x2c0,2)
    for i in range(1,41):tick(2,62,0,i>=25)
    original=0x8000a109,0x22
    putgroups(original)
    tick(2,63,1,True)
    tick(10,0,2,False)
    print(checks,'visibility checks passed, including duplicate passes, both eyes, chained actions, a parts swap and resets.')
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as z:test(z.read(ROOT+'exefs/subsdk1'))
