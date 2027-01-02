from volcanic import QIDS
from sim import *
from runtime import HUNTS,UNLOCK as V8_IDS,BLACK,SAND
from coast import Q,COAST,connections
UNLOCK={**V8_IDS,Q:11102}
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
        s.stub(G+0x39b848,'movw r1,#11197\ncmp r0,r1\nmov r0,#0\nmovteq r0,#0x802')
        s.put(REC+8,Q);s.put(REC+12,data)
        for reg,x in [(UC_ARM_REG_R1,q),(UC_ARM_REG_R2,star),(UC_ARM_REG_R3,ACT),(UC_ARM_REG_R12,G+0x3bb318)]:
            s.u.reg_write(reg,x)
        s.call(0x17a700,TABLE)
        assert [s.get(TABLE+4*j+4) for j in range(s.get(TABLE))]==expected
    print('G1 board insertion after Sandy Plains, category, rank and absence checks passed.')
    old=Sim(b).table()
    s=Sim(after)
    new=s.table()
    assert new==old+[(q,65536) for q in [Q,*QIDS]] and Q not in dict(old)
    print(len(old),'previous quests unchanged. New rows',new[-14:])
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for q,src,dst,label in [(Q,5,42,132),(11199,5,40,131),(11399,5,32,None),(11198,3,38,None),(11369,18,39,130),(11153,18,34,125),(0,5,5,None)]+[(q,5,40,131) for q in HUNTS]+[(q,5,42,132) for q in QIDS]:
        s.put(MGR+0xe0,q)
        for kind in (49,54,55,56,58):
            s.put(R+8,kind);s.put(R+12,src);s.call(0x17a400)
            assert s.get(R+12)==dst,(kind,q,s.get(R+12))
        s.put(R,11);s.put(R+20,A);s.put(A+8,q);s.put(A+16,src)
        s.call(0x158854)
        print(q,dst,s.get(R))
        if label:assert s.get(R)==label
        if q in UNLOCK or q==11399 or q in QIDS:
            s.put(R,TABLE);s.put(R+16,ACT);s.put(ACT+0x94,5)
            s.call(0x17c600)
            raw=bytes(s.u.mem_read(s.get(R)+52,16))
            assert raw==struct.pack('<4f',*([1.2 if q==Q or q in QIDS else 1.]*2),0.,0.),(q,raw.hex())
            for i in range(12):
                s.put(R,TABLE);s.put(R+16,ACT);s.put(ACT+0x94,5);s.put(ACT+0x98,i)
                s.call(0x17a500)
                d=bytes(s.u.mem_read(s.get(R)+44,8))
                if q==Q or q in QIDS:assert d==struct.pack('<fhh',*zoom[i]),(i,struct.unpack('<fhh',d))
                elif q in V8_IDS:assert d==b[256+0x17a600+i*8:256+0x17a608+i*8]
    for j,mon in enumerate((32,44,56)):
        s.put(G+0x1597ea4+8*j,mon);s.put(G+0x1597ea8+8*j,10+j);s.put(G+0x1732a68+4*(10+j),A+0x90000+256*j)
        for k in (40,42,43,44):s.put(A+0x90000+256*j+4*k,mon*100+k)
    s.put(G+0x188ca48,ACT);s.put(ACT+0x48,5)
    clocks=M+0x24db00
    s.u.mem_write(clocks,b'~'*(15*32))
    for q in [11399,*UNLOCK,11399,BLACK,Q,11399]:
        s.put(MGR+0xe0,q)
        ptr=s.call(0x10d38)
        if q==Q:
            assert ptr==M+COAST,(q,hex(ptr-M))
            assert s.u.mem_read(ptr+5,2)==bytes([42,0])
            assert list(struct.unpack('<13H',s.u.mem_read(ptr+130,26)))==connections()
            continue
        assert ptr==M+(SAND if q in UNLOCK else 0x1b8ef0),(q,hex(ptr-M))
        assert s.u.mem_read(ptr+5,1)[0]==(40 if q in UNLOCK else 32)
        assert s.get(ptr+156)==(81 if q in UNLOCK else 61)
        if q in UNLOCK:
            assert s.get(s.get(ptr+160)+61*16)==3240
            assert s.get(s.get(ptr+160)+63*16)==4440
            assert s.get(s.get(ptr+160)+67*16)==5640
            assert s.get(ptr+128)&65535==257
            assert int.from_bytes(s.u.mem_read(ptr+138,2),'little')&512
    assert s.u.mem_read(clocks,15*32)==b"~"*(15*32)
    s.put(ACT+0x48,3)
    assert not s.call(0x10d38)
    for q in [11378,BLACK,11291,11290]:
        s.put(MGR+0xe0,q)
        slot=s.call(0x10a48,TABLE)
        if q==11378:ref=slot,s.get(TABLE)
        if q==BLACK:assert (slot,s.get(TABLE))==ref and slot!=0xffffffff
        if q in (11290,11291):assert slot==0xffffffff
    print('Isolated Dunes / Sandy Plains stage masks and DE Black Diablos owner passed.')
    for q,star in [(11290,12),(11291,14),(11292,14),(11369,14),(11199,11),(11293,12)]:
        s=Sim(after)
        s.put(R,q//100);s.put(R+16,q%100);s.put(R+8,100)
        assert s.call(0x17ab00)==0 and q//100-s.get(R+8)==star,(q,s.get(R+8))
    print('Clear awards match the three board ranks. Lucent and the G1 tour retain their ranks.')
    for q in (11199,11279,11280,11399):
        s=Sim(after);s.put(MGR+0xe0,q)
        for a in range(12):
            s.put(R+8,58);s.put(R+12,5);s.put(R+32,a);s.call(0x17a400)
            assert s.get(R+12)==(32 if q==11399 else 40)
    print("Only m40 rooms used on Nibelsnarf and other Sandy Plains quests.")
    # Check both return values of the game-side G1 unlock routine.
    for val in (0,1):
        s=Sim(after)
        s.stub(G+0x3b2174,f'str r1,[r4,#4]\nmov r0,#{val}')
        for q,ref in UNLOCK.items():
            s.put(R+8,q);s.put(R+4,TABLE);s.put(TABLE,0)
            assert s.call(0x17a100)==1 and s.get(TABLE)==val and s.get(TABLE+4)==ref
def tour_pass(after,old,read):
    # Execute the supplied mod's tour handler. Supply the real data rows
    # through a stand-in for GU's resource service and log board_put calls.
    s=Sim(after)
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    s.put(R,TABLE);s.put(R+4,11103);s.put(R+8,11);s.put(R+12,REC);s.put(REC+12,11<<16|1)
    for q in (10547,11372,10445,11137,11399,11198,11199,Q):
        path='loc/quest/questData/questData_%07d.ext'%q
        data=read(path) if q==Q else old('romfs/nativeNX/'+path)
        s.u.mem_write(A+0x80000+q*32,data[4:36])
    s.stub(G+0x3ba50c,'mov r0,r1')
    s.stub(G+0x39b848,'mov r2,#0\nmovt r2,#0x0808\nadd r0,r2,r0,lsl #5')
    s.stub(G+0x3bb318,'ldr ip,[r0]\nadd ip,ip,#1\nstr ip,[r0]\nstr r1,[r0,ip,lsl #2]\nstrh ip,[r0,#0x4e]')
    s.call(0x126b0)
    ids=[s.get(TABLE+4+4*j) for j in range(s.get(TABLE))]
    assert ids==[11137,11198,11199,Q],ids
    s.call(0x126b0)
    assert s.get(TABLE)==4
    print('Simulated G1 board pass, mod tours in order:',ids)
