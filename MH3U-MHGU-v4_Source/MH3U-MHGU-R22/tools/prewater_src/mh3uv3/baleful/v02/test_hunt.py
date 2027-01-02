"""Optional regression test using the Baleful v1 ARM test harness."""
from pathlib import Path
from battlecheck import Battle, REC, reg
from upgrade import BOSS

def cases():
    mod = Path('Patch')
    reg.DATA = 0x173200
    hunt = Battle((mod/'exefs/subsdk1').read_bytes(),(mod/BOSS).read_bytes())
    for late in (False,True):
        for pattern in range(8):
            hunt.load()
            for rage in (0,1,0):
                for i,part in enumerate((6,0,7)):
                    hunt.cpu.mem_write(REC+0x3bc+12*part,bytes([2 if pattern>>i&1 else 1]))
                bits = hunt.frame(late,rage,actor=3331,q=11163)
                hunt.confirm(bool(rage))
                for i,group in enumerate((1,6,11)):
                    broken = bool(pattern>>i&1)
                    assert bool(bits & (1<<group)) != broken, (late,pattern,rage,i,hex(bits))
                    assert bool(bits & (1<<(group+2))) == broken, (late,pattern,rage,i,hex(bits))
    print('PASS all 8 break combinations in calm, rage and recovery on both update paths (48 cases)')
if __name__ == '__main__':
    cases()
