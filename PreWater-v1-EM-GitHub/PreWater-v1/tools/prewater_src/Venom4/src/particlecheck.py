"""Check the released ARC through the mod's path hook and both Uroktor PELs."""
from sim import *
from tour import Q
from port import arc,NX
from molten import BASE
from collections import Counter
import re
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
def simulate(z):
    s=Sim(z.read(ROOT+'exefs/subsdk1'))
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    changed=stayed=0
    hit=set()
    for q in [11199,Q,11198,0,11399,11369,2030802,Q,0]:
        s.put(MGR+0xe0,q)
        for kind in (47,48,49,57,58):
            for species in (0x28,0x1027,0x1028,0x1029,0x1128,0x1d28,0x13371028):
                s.put(R+8,kind);s.put(R+12,species);s.put(R+32,77)
                s.call(0x17a400)
                actual=s.get(R+12)
                match=kind==48 and q==Q and species&0xffff==0x1028
                assert actual==(species|0xd00 if match else species),(q,kind,hex(species),hex(actual))
                assert s.get(R+8)==kind and s.get(R+32)==77
                if match:
                    changed+=1
                    assert actual&0x1000
                    hit.add('arc/enemy/ems%03d_%02d.arc'%(actual&255,actual>>8&15))
                else:stayed+=1
    assert hit=={'arc/enemy/ems040_13.arc'}
    print('Enemy path',hit,'matches',changed,'other requests unchanged',stayed)
    return z.read(ROOT+NX+hit.pop())

def pel(b):
    assert b[:8]==b'PEL\0\x0f\x00\x00\x00'
    pos=8
    for i in range(3):
        count=int.from_bytes(b[pos:pos+4],'little');pos+=4
        for _ in range(count):
            ln=b[pos];name=b[pos+1:pos+1+ln].decode().replace(chr(92),'/')
            pos+=ln+3
            yield (i,struct.unpack_from('<H',b,pos+48)[0]),(name,b[pos:pos+160])
            pos+=160
    assert pos==len(b)

def effect(b,mask,paths):
    magic,ver,size,fps,n,m=struct.unpack_from('<4sIIfHH',b)
    assert (magic,ver,size,fps,n)==(b'EFL\0',0x20120306,len(b)-48,60.,4)
    footer=struct.unpack_from('<I',b,44)[0]
    if footer:assert footer==size-16
    tail=struct.unpack_from(f'<{m}I',b,48+16*n)
    assert all(o%16==0 and o+112<=size and b[o+48]==j for j,o in enumerate(tail))
    rows=[struct.unpack_from('<4I',b,48+16*j) for j in range(n)]
    offsets=sorted({w>>8 for r in rows for w in r}|set(tail)|{size,footer or size})
    assert min(offsets)==(16*n+4*m+15)&~15
    assert all(x%16==0 and 0<x<=size for x in offsets)
    end=dict(zip(offsets,offsets[1:]))
    used=set()
    for head,unit,key,parm in rows:
        h,u,k,p=[b[48+(w>>8):48+end[w>>8]] for w in (head,unit,key,parm)]
        assert (len(h),len(k),len(p))==(192,16,80)
        assert unit&255 in (5,25) and len(u) in (336,512,528)
        flags,ground=struct.unpack_from('<II',h)
        assert ground==0xffffffff
        assert u[72:76]==u[76:80] and u[72:76].hex() in ('d67828ff','b23400ff','ffb533ff')
        refs=set(a.decode().replace(chr(92),'/') for a in re.findall(rb'effect\\base\\[a-zA-Z_0-9]+',u))
        assert refs and refs<=paths
        if flags&mask:used.update(i.split('/')[-1] for i in refs)
    assert not any(v in b for v in (b'cm202_020',b'cm202_022',b'cm101_000',b'cm090_01',b'cm100_008'))
    assert {'cm202_041','cm100_064','cm102_003'}<=used
    return used

def check(z):
    base={(n,t):d for n,t,d in arc(BASE.read_bytes())}
    rows=list(arc(simulate(z)));out={(n,t):d for n,t,d in rows}
    assert len(out)==len(rows)==len(base)+4 and set(base)<=set(out)
    assert set(out)-set(base)=={('effect/cm/cv042_%03d'%i,0x6d5ae854) for i in (1,4,5,6)}
    diff=[k for k in base if base[k]!=out[k]]
    assert len(diff)==2 and {k[0] for k in diff}=={'effect/pel/em/ems040_00'+s for s in 'cu'}
    paths={n for n,t in out}
    calls=set()
    for key in diff:
        native=dict(pel(base[key]));actual=dict(pel(out[key]))
        assert set(native)==set(actual)
        for (g,id),(name,rec) in actual.items():
            orig,old=native[g,id]
            if 'cv042_' not in name:
                assert (name,rec)==(orig,old)
                continue
            calls.add((key[0][-1],g,id))
            assert name==orig.replace('cm202_','cv042_')
            assert rec[112]==0 and rec[:72]+rec[76:112]+rec[113:]==old[:72]+old[76:112]+old[113:]
            mask=struct.unpack_from('<I',rec,72)[0]
            used=effect(out[name,0x6d5ae854],mask,paths)
            if 40<=id<=42:assert 'cm100_009' in used
            print(key[0][-1],g,id,name,hex(mask),sorted(used))
    assert calls=={('c',1,x) for x in (0,5,6,40,41,42)}|{('u',2,1400)}
    print('All seven contacts use private molten lists. Original non-PEL assets and unrelated slots are intact.')
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as z:check(z)
