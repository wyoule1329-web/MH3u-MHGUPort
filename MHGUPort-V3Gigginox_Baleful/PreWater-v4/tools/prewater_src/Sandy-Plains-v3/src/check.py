from sim import *
from runtime import patch
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
def exercise(b,after,zoom):
    from unicorn.arm_const import UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12
    for q,star,available,data,expected in [
             (11198,11,1,0x0b0a03,[11198,Q]),
             (11198,11,0,0x0b0a03,[11198]),
             (11198,11,1,0x0b0a01,[11198]),
             (11198,11,1,0x0c0a03,[11198]),
             (11198,10,1,0x0b0a03,[11198]),
             (11197,11,1,0x0b0a03,[11197])]:
        s=Sim(after)
        s.stub(G+0x3bb318,'ldr ip,[r0]\nadd ip,ip,#1\nstr ip,[r0]\nstr r1,[r0,ip,lsl #2]')
        s.stub(G+0x3ba50c,'mov r0,r1' if available else 'mov r0,#0')
        s.stub(G+0x39b848,'movw r1,#11199\ncmp r0,r1\nmov r0,#0\nmovteq r0,#0x802')
        s.put(REC+8,Q);s.put(REC+12,data)
        for reg,x in [(UC_ARM_REG_R1,q),(UC_ARM_REG_R2,star),(UC_ARM_REG_R3,ACT),(UC_ARM_REG_R12,G+0x3bb318)]:
            s.u.reg_write(reg,x)
        s.call(0x17a700,TABLE)
        assert [s.get(TABLE+4*j+4) for j in range(s.get(TABLE))]==expected
    print('G1 board insertion after Tundra, category, rank and absence checks passed.')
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

def tour_pass(after,old,read):
    # Execute the supplied mod's tour handler. Supply the real data rows
    # through a stand-in for GU's resource service and log board_put calls.
    s=Sim(after)
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    s.put(R,TABLE);s.put(R+4,11103);s.put(R+8,11);s.put(R+12,REC);s.put(REC+12,11<<16|1)
    for q in (10547,11372,10445,11137,11399,11198,11199):
        path='loc/quest/questData/questData_%07d.ext'%q
        data=read(path) if q==Q else old('romfs/nativeNX/'+path)
        s.u.mem_write(A+0x80000+q*32,data[4:36])
    s.stub(G+0x3ba50c,'mov r0,r1')
    s.stub(G+0x39b848,'mov r2,#0\nmovt r2,#0x0808\nadd r0,r2,r0,lsl #5')
    s.stub(G+0x3bb318,'ldr ip,[r0]\nadd ip,ip,#1\nstr ip,[r0]\nstr r1,[r0,ip,lsl #2]\nstrh ip,[r0,#0x4e]')
    s.call(0x126b0)
    ids=[s.get(TABLE+4+4*j) for j in range(s.get(TABLE))]
    assert ids==[11137,11198,11199],ids
    s.call(0x126b0)
    assert s.get(TABLE)==3
    print('Simulated G1 board pass, mod tours in order:',ids)
