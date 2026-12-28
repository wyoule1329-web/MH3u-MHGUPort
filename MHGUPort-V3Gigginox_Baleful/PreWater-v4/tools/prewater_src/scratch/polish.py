from pathlib import Path
p=Path('Lucent-v2/src/test_runtime.py')
s=p.read_text()
ex=Path('scratch/testui.py').read_text()
s=s.replace('    s.stub(G+0x50b64', '''    from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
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
            expected=(0.,0,0) if qid==11216 else (3.,44,-6) if area==0 else (1.25,0,0) if qid==Q else (1.8,-8,0)
            assert (round(actual[0],3),*actual[1:])==expected
    print('All six minimap routes verified with original map-record handler.')
    s.stub(G+0x50b64''')
p.write_text(s)
p=Path('Lucent-v2/src/verify.py')
s=p.read_text().replace('import build,','import test_tower, emc, build,').replace('len(hashes)==18','len(hashes)==40').replace('All 18','All 40')
s=s[:s.index('        for n in (\'a00\'')]+'''        cmd=next(b for n,t,b in rows if t==0x3aabba02)
        ver,groups=emc.parse(cmd)
        assert ver==0x20120804 and emc.build(groups)==cmd
        assert groups[1][9]==bytes([20,114,255])
        assert all(b'\\x92\\x00' not in x for x in groups[1][:120])
        assert groups[8][0].count(bytes([2,1]))==29
        count=sum(len(list(port.arc(read(n)))) for n in hashes if n.endswith('.arc'))
        assert count==1145
        print('All',count,'ARC entries, six power values, the command table and projectile status verified.')
        test_tower.check(read)
if __name__=='__main__':verify(Path(sys.argv[1]))
'''
p.write_text(s)
