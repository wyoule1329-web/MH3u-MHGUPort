"""Validate quest art, live module handlers and the contents of the shipped files offline."""
from sim import *
from crater import *
import expedition as e, catalogue
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
def board(raw):
    s=Sim(raw)
    actual=G+0x1634c00;slot=G+0x183ff74
    original=bytes((i*7+13)%256 for i in range(384))
    s.u.mem_write(actual,original);s.put(slot,actual)
    for q,stage in [(11199,5),(TOUR,5),*((q,5) for q in QIDS),(11120,5),(11223,8),(TOUR,5),(11399,5),(0,5)]:
        active=q in [TOUR,*QIDS]
        s.put(R,s.get(slot)+stage*12);s.put(R+16,REC)
        s.put(REC+8,q);s.put(REC+16,stage)
        before=s.u.mem_read(REC,365)
        assert not s.call(0x1589f0)
        current=s.get(slot)
        assert current==(M+ART if active else actual)
        assert s.u.mem_read(actual,384)==original
        expect=bytearray(original)
        if active:expect[60:68]=original[96:104]
        assert s.u.mem_read(current,384)==expect
        assert before==s.u.mem_read(REC,365)
        assert s.u.mem_read(s.get(R),8)==expect[stage*12:stage*12+8],(q,stage)
        if active:assert s.get(s.get(R)+8)==132
    print('Quest detail panel tested with synthetic GUI table. Both picture fields select Volcano and restore on Dunes. Quest records unchanged.')

def lookup(raw,old,read):
    s=Sim(raw);u=s.u
    u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    base=G+0x1597ea4
    native={}
    for j,id in enumerate(sorted({i for tup in IDENT.values() for i in tup})):
        s.put(base+8*j,id);s.put(base+8*j+4,j)
        row=A+0xa0000+j*256
        s.put(G+0x1732a68+4*j,row)
        native[id]=[20000+j*10+i for i in range(5)]
        for k,f in zip(FIELDS,native[id]):s.put(row+k*4,f)
    s.u.mem_map((G+0x2126a64)&~4095,4096)
    s.put(G+0x2126a64,TABLE);s.put(TABLE,TABLE+0x80)
    s.put(TABLE+0x80+0x38,A+0x55000)
    s.stub(A+0x55000,'str r2,[r0,#4]\nstr r3,[r0,#8]\nmov r0,#1')
    s.put(G+0x188ca48,ACT);s.put(ACT+0x48,5)
    route={(n,t)for n,t,b in arc(read('loc/arc/stage/map_com/m42.arc'))}
    count=0
    for i,(q,m) in enumerate(QIDS.items()):
        target,actor=IDENT[m]
        s.put(MGR+0xe0,q)
        assert s.call(0xdd18,actor)==target,(q,actor,target)
        assert s.call(0xdd18,0x1028)==0x1028
        for kind,src,dst in [(49,5,42),(54,5,42),(55,5,42),(56,5,42),(58,5,42),(48,0x1028,0x1d28),(48,actor,0xd55 if q==11276 else actor)]:
            s.put(R+8,kind);s.put(R+12,src);s.call(0x17a400)
            assert s.get(R+12)==dst,(q,kind,src,s.get(R+12))
        p=s.call(0x10d38)
        assert p==M+DESC+512*i and s.get(p+156)==10 and s.get(p+160)==p+256
        assert s.get(p+4)&65535==5+256*42
        ids=native[actor].copy()
        if m in OWNERS:
            buf=old('mhgu_de/'+OWNERS[m]+'.bin')
            start=struct.unpack_from('<I',buf,buf.index(b'FILE')+4)[0]+8
            ids+=list(struct.unpack_from('<5I',buf,start+160))
        elif actor>255:ids+=native[actor&255]
        for k,f in enumerate(ids):
            kind=list(TYPES)[k%5]
            path=routepath(m,kind)
            assert (path,TYPES[kind]) in route
            crc=zlib.crc32(path.replace('/',chr(92)).encode())^0xffffffff
            s.put(R,0);s.put(R+4,f);s.put(TABLE+4,0);s.put(TABLE+8,0)
            val=s.call(0x110a0)
            assert (val,s.get(R),s.get(TABLE+4),s.get(TABLE+8))==(1,1,crc,TYPES[kind]),(q,kind,f,val,s.get(TABLE+4),crc)
            count+=1
        s.put(R,112);s.put(R+16,q%100);s.put(R+8,100)
        assert s.call(0x17ab00)==0 and 112-s.get(R+8)==H[m][-1]
        s.stub(G+0x3b2174,"str r1,[r4,#4]\nldr r0,[r4,#8]")
        for v in (0,1):
            s.put(ACT+0xa08,v)
            s.put(R+8,q);s.put(R+4,ACT+0xa00)
            assert s.call(0x17a100)==1 and s.get(ACT+0xa00)==v and s.get(ACT+0xa04)==ANCHOR[H[m][-1]]
    print(count,'resource lookups matched the packed movement data. All Coastal Volcano target IDs, stage paths, unlock and clear ranks passed.')
def validate(full,base,v4):
    z=zipfile.ZipFile(full);src=zipfile.ZipFile(base);prior=zipfile.ZipFile(v4)
    raw=z.read(ROOT+'exefs/subsdk1')
    old=lambda n:src.read(ROOT+NX+n)
    read=lambda n:z.read(ROOT+NX+n)
    board(raw)
    lookup(raw,old,read)
    assert Sim(raw).table()==Sim(prior.read(ROOT+'exefs/subsdk1')).table()+[(q,65536)for q in QIDS]
    for q,m in QIDS.items():
        result=port.quest(lambda path:z.read(ROOT+path),q)
        rows=list(arc(read(f'loc/arc/quest/q{q:07}.arc')))
        target,actor=IDENT[m]
        tpl,name,a,eat,sleep,star=H[m]
        d=rows[-1][2]
        assert len(d)==369 and d[18:24]==bytes([star,5,5,0,50,3])
        assert d[31]==1 and struct.unpack_from('<HH',d,32)==(target,1) and not any(d[36:46])
        assert struct.unpack_from('<H',d,100)[0]==actor and not any(d[113:165]) and not any(d[204:214])
        donor=e.reference(old,tpl)
        assert d[214]==donor[-1][2][214] and not any(d[215:223])
        assert [b for n,t,b in e.reward(rows)]==[b for n,t,b in e.reward(donor)]
        assert name in result[2]
        supply=next(b for n,t,b in rows if '/supp/' in n)
        assert struct.unpack_from('<8H',supply,24)==(catalogue.itemnames().index('Cool Drink'),2)*4
        _,count,_,start,_,*coords=struct.unpack('<fIIIf3f',rows[0][2])
        p=np.array(coords)
        assert count==1 and start==a and abs(floor(a,p)-p[1])<.03
        assert navigation.obstacles(a,p)>600 and all(np.linalg.norm((p-pos)[::2])>r+200 for u,v,pos,r,*_ in paths_cached() if u==a)
        print(q,name,'G',star-10,DISPLAY[a],'start',result[1],'icon',d[214])
if __name__=='__main__':validate(*sys.argv[1:4])
