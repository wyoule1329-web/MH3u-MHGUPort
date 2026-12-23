from sim import *
from runtime import patch
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
def exercise(b,after,zoom):
    old=Sim(b).table()
    s=Sim(after)
    new=s.table()
    assert new==old+[(Q,65536)] and Q not in dict(old)
    print(len(old)-2,'previous quests unchanged. New row',new[-1])
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for q,src,dst,label in [(Q,5,40,131),(11399,5,32,None),(11198,3,38,None),(11369,18,39,130),(11153,18,34,125),(0,5,5,None)]:
        s.put(MGR+0xe0,q)
        for kind in (49,54,55,56,58):
            s.put(R+8,kind);s.put(R+12,src);s.call(0x17a400)
            assert s.get(R+12)==dst,(kind,q,s.get(R+12))
        s.put(R,11);s.put(R+20,A);s.put(A+8,q);s.put(A+16,src)
        s.call(0x158854)
        print(q,dst,s.get(R))
        if label:assert s.get(R)==label
        if q in (Q,11399):
            for i in range(12):
                s.put(R,TABLE);s.put(R+16,ACT);s.put(ACT+0x94,5);s.put(ACT+0x98,i)
                s.call(0x17a500)
                d=bytes(s.u.mem_read(s.get(R)+44,8))
                assert (d==struct.pack('<fhh',*zoom[i]))==(q==Q),(q,i,struct.unpack('<fhh',d))
    # Check both return values of the game-side G1 unlock routine.
    for val in (0,1):
        s=Sim(after)
        s.stub(G+0x3b2174,f'str r1,[r4,#4]\nmov r0,#{val}')
        s.put(R+8,Q);s.put(R+4,TABLE);s.put(TABLE,0)
        assert s.call(0x17a100)==1 and s.get(TABLE)==val and s.get(TABLE+4)==11102
if __name__=='__main__':
    b=zipfile.ZipFile('Lucent-v5/build/MH3U-Port-Lucent-v5.zip').read(ROOT+'exefs/subsdk1')
    zoom=[(1.5,i,0) for i in range(12)]
    exercise(b,patch(b,zoom),zoom)
