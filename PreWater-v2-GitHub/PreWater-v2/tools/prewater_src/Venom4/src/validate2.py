"""V2 offline integration checks. GU main routines and stock data are stubbed."""
from journal import *
from ship import PACK
import sim as s, equip,re
from unicorn.arm_const import *
from particlecheck import pel
from plume import EFL
def ips(raw):
    out={};i=5
    while i<len(raw)-4:
        addr,n=struct.unpack_from('>IH',raw,i)
        out[addr-256]=raw[i+6:i+6+n];i+=6+n
    return out
def exercise(raw,ipsraw):
    patch=ips(ipsraw);x=s.Sim(raw)
    x.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    x.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    assert x.get(s.M+0x1bd468)==s.M+LIST
    assert f.u(patch[0x5b0ce4])+0x5b0ba0+s.G==s.M+ORDER
    for loc in [0x5246bc,0x524750,0x55ff3c,0x55ff84,0x5b0cb8]:
        assert patch[loc][0]==(160 if loc==0x55ff3c else 161)
    # GU has 123 rows. Supply distinct data so stray writes or lost
    # positions are caught. Use every installed DE NOTE payload below.
    stock=b''.join(struct.pack('<IHBBHHBBBB',i,i+100,4,3,i,65535,3,1,1,0)for i in range(123))
    x.u.mem_write(s.G+0x162d9f0,stock)
    for i in range(123):x.put(s.G+0x1631ef4+4*i,i)
    x.call(0x18040)
    assert bytes(x.u.mem_read(s.M+LIST,len(stock)))==stock
    assert bytes(x.u.mem_read(s.M+LIST+156*16,96))==notes()
    assert set(x.get(s.M+ORDER+i*4)for i in range(161))==set(range(161))
    x.stub(s.M+0xfa08,'mov r0,#28\nstr r0,[r3]\nmovw r0,#0\nmovt r0,#0x808')
    idx=s.M+0x1b99dc
    loaded=[];excluded=set()
    for i in range(44):
        p=idx+208*i
        key=bytes(x.u.mem_read(x.get(p),48)).split(b'\0')[0].decode()
        entry=x.get(p+16)>>16
        if not entry:
            if key.startswith('apex_'):excluded.add(x.get(p+4)&65535)
            assert (key.endswith('_tail') or key.startswith('apex_') or x.get(p+4)&65535 in {k for k,*_ in EXTRA}),key
            continue
        record=dict(f.sections(read('mhgu_de/'+key+'.bin')))[b'NOTE']
        assert len(record)==28
        x.u.mem_write(0x8080000,record)
        x.call(0x18284,i)
        assert x.u.mem_read(s.M+LIST+entry*16,16)==record[:16]
        loaded.append(entry)
    assert sorted(loaded)==list(range(123,156))
    assert len(excluded)==8 and not any((x.get(s.M+LIST+16*i+4)&65535)in excluded for i in range(123,161))
    print("All eight registered Apex IDs excluded from the extended list.")
    order=[x.get(s.M+ORDER+i*4)for i in range(161)]
    assert sorted(order)==list(range(161))
    assert x.u.mem_read(s.M+LIST,123*16)==stock
    assert bytes(x.u.mem_read(s.M+LIST+156*16,96))==notes()
    for i in range(161):
        x.put(s.R+20,i);x.put(s.R,0)
        assert x.call(0x186b4)==0 and x.get(s.R)==0xffffffff
    for i in range(156,161):
        x.put(s.R+24,i);x.put(s.R,0)
        assert x.call(0x18894)==1 and x.get(s.R)==1
    print('161 displayed positions. 123 GU fixture rows intact, 33 DE packages, G Crimson Fatalis and 4 MH3U rows. Padding and permutation intact.')
    # Run patched entry in emulated main. Stub em_index(mgr->ID) to
    # identity to exercise every native reg_icon slot.
    x.u.mem_write(s.G+0x560ca4,patch[0x560ca4]);x.stub(s.G+0x50b64,'nop')
    for i in range(181):
        x.u.reg_write(UC_ARM_REG_R1,i)
        assert x.call(0x560ca4-SHIFT)==x.get(s.M+0x1bce9c+4*i)
    for mid,host,name,kind,stars,cell in NEW:
        x.u.reg_write(UC_ARM_REG_R1,mid)
        assert x.call(0x560ca4-SHIFT)==196+cell
        x.put(s.R+4,mid);assert x.call(0x179000)==1 and x.get(s.R)==name
        x.put(s.R+4,cell+200);assert x.call(0x1c7e8)==1 and x.get(s.R)==197+cell
        for i,target in enumerate([0x1dda4,0x1deb0,0x1db68,0x1dc3c,0x1dcf0]):
            x.stub(s.M+target,'ldrh r0,[r0,#4]')
            x.put(s.R+4,mid)
            assert x.call(0x17fe00+128*i)==host
    print('181 original icon indices, 4 monster name and icon aliases, 2 size and 3 stat redirects per alias passed.')
def look(files):
    for size,step in [('sd',72),('hd',144)]:
        n=f'mhgu_de/micon_{size}.tex'
        before=np.asarray(tex.decode(read(n)));after=np.asarray(tex.decode(files[NX+n]))
        mask=np.ones(before.shape[:2],bool)
        for *_,cell in NEW:
            dx,dy=cell%7*step,cell//7*step
            mask[dy:dy+step,dx:dx+step]=False
            assert (after[dy:dy+step,dx:dx+step,3]>100).sum()>step*step*.24
        assert np.array_equal(before[mask],after[mask])
    for q,byte in [(HUNT,238),(PEAK,239)]:
        ext=files[NX+f'loc/quest/questData/questData_{q:07}.ext']
        assert ext[214]==byte and ext==list(arc(files[NX+f'loc/arc/quest/q{q:07}.arc']))[-1][2]
    print('Packed and loose quest graphics agree. Existing SD/HD pixels unchanged.')
def main():
    with zipfile.ZipFile(PACK)as z0:
        files={n[len(ROOT):]:z0.read(n)for n in z0.namelist()}
    exercise(files[f.SUB],files[f.IPS]);look(files)
if __name__=='__main__':main()
