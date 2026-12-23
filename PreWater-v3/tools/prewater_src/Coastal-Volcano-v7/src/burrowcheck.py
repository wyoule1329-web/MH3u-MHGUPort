"""Test the packed ARM effect handler against native Uroktor motion and particle records."""
from sim import *
from unicorn.arm_const import *
from collections import Counter
from port import arc
from tour import Q,wildlife
import itertools
BASE=Path('scratch/gu/nativeNX/arc/enemy/ems040_00.arc')
def contacts():
    files={(n,d[:4]):d for n,t,d in arc(BASE.read_bytes())}
    pel=files['effect/pel/em/ems040_00c',b'PEL\0']
    assert struct.unpack_from('<III',pel,4)==(15,0,6)
    pos=16;slots={}
    for i in range(6):
        length=pel[pos]
        name=pel[pos+1:pos+1+length].decode().replace(chr(92),'/')
        pos+=length+3
        slot=struct.unpack_from('<H',pel,pos+48)[0];pos+=160
        data=files[name,b'EFL\0'];masks=Counter();rgb=set()
        for j in range(struct.unpack_from('<H',data,16)[0]):
            head,unit=struct.unpack_from('<II',data,48+16*j)
            flag=struct.unpack_from('<I',data,48+(head>>8)+4)[0]
            masks[flag]+=1
            if flag==8:rgb.add(data[48+(unit>>8)+72:48+(unit>>8)+75].hex())
        assert masks[8] and masks[2] and {'d67828','b23400'}<=rgb
        assert {v for v in masks if v&9}=={8}
        slots[slot]=name
        print('Uroktor contact',slot,name,'lava emitters',masks[8],'excluded soil',masks[2]+masks[0x22])
    assert set(slots)=={0,5,6,40,41,42}
    found=0
    for (n,magic),data in files.items():
        if magic!=b'PSL\0':continue
        for i in range(struct.unpack_from('<H',data,6)[0]):
            item=struct.unpack_from('<I',data,8+i*4)[0]
            if not item:continue
            off=struct.unpack_from('<I',data,item+8)[0]
            mask,*ids=struct.unpack_from('<I32H',data,off)
            kinds=struct.unpack_from('<32I',data,off+68)
            for slot in range(32):
                if mask>>slot&1 and kinds[slot]==3:
                    assert ids[slot] in slots
                    found+=1
    assert found>0
    print(found,'native motion entries routed through PEL c.')
    return set(slots)
def exercise(module):
    slots=contacts()
    actors=[(a,r[0]) for a,rs in wildlife().items() for r in rs if r[0]==0x1028]
    assert Counter(actors)=={(7,0x1028):2,(9,0x1028):3}
    s=Sim(module);u=s.u
    u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    # The module fills the continuation cell on startup. Stop at the same
    # point as GU, immediately after the pair of displaced instructions.
    cont=M+0x5ff4+s.get(M+0x5ffc)
    assert cont==M+0x1b15fc
    s.put(cont,END)
    assert bytes(u.mem_read(M+0x5fc4,4))==asm(0x5fc4,'bl 0x17c800')
    sp=A+0x1f0000
    def run(q,em,a,eid,slot,request=TABLE,ptr=R,actor=ACT):
        s.put(MGR+0xe0,q);s.put(ACT+0xb5f0,em);s.put(ACT+0x1054,a)
        u.mem_write(TABLE,bytes(256));s.put(TABLE+20,0x40008022);s.put(TABLE+108,0x23)
        before=bytearray(u.mem_read(TABLE,256));s.put(sp+32,request)
        if slot<32:
            u.mem_write(R+4+2*slot,struct.pack('<H',eid));s.put(R+0x44+4*slot,3)
        for reg,v in [(UC_ARM_REG_SP,sp),(UC_ARM_REG_LR,END),(UC_ARM_REG_R2,ptr),
                      (UC_ARM_REG_R3,slot),(UC_ARM_REG_R5,actor)]:
            u.reg_write(reg,v)
        u.emu_start(M+0x5fb8,END,count=5000)
        assert u.reg_read(UC_ARM_REG_PC)==END and u.reg_read(UC_ARM_REG_SP)==sp
        assert u.reg_read(UC_ARM_REG_R0)==0x73e0 and u.reg_read(UC_ARM_REG_R1)==(ptr+2*slot)&0xffffffff
        assert u.reg_read(UC_ARM_REG_R5)==actor
        match=(q==Q and em==0x1028 and a in (7,9) and eid in slots and slot<32 and request and ptr and actor)
        if match:
            struct.pack_into('<I',before,20,0x40088022)
            struct.pack_into('<I',before,108,9)
        assert u.mem_read(TABLE,256)==before,(q,em,a,eid,slot,s.get(TABLE+108))
        return bool(match)
    counts=Counter(run(*case) for case in itertools.product(
        [Q,11199,0,2040714],[0x1028,0x1029,0x28],[7,9,0,8,10],[*sorted(slots),7,39,43,230,1102],[0,15,31]))
    for i,kw in enumerate([{'request':0},{'ptr':0},{'actor':0},{}]):
        assert not run(Q,0x1028,7,40,32 if i==3 else 0,**kw)
    print('Packed effect handler checked.',counts[True],'lava overrides,',counts[False]+4,'unchanged requests including invalid inputs.')
    assert counts[True]==36
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as z:exercise(z.read(ROOT+'exefs/subsdk1'))
