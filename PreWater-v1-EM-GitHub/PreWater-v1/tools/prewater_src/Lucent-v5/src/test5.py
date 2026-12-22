from lucent5 import *
import test_runtime as sim
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC,UC_ARM_REG_R1
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
def msg(b):
    return [s.decode() for s in b[-u(b,32):].split(b'\0')[:u(b,24)]]
def check_quest(read,old,src,gu):
    a=read(DATA)
    assert port.quest(read,Q)[1]=='The Invisible Predator'
    assert [k for k,(x,y) in enumerate(zip(a,old(DATA))) if x!=y]==[26]
    assert a[26]==12 and a[18]==14 and a[19]==5
    text=msg(next(b for k,t,b in arc((gu/'eng/arc/resident_eng.arc').read_bytes()) if k.endswith('questMessage_eng')))
    assert text[48+a[26]]=='HR 13 and up'
    assert text[48+old(DATA)[26]]=='HR 9 and up'
    for ref in (11413,11456,11457):
        refdata=(gu/f'loc/quest/questData/questData_{ref:07}.ext').read_bytes()
        assert refdata[18:20]==a[18:20] and refdata[26]==a[26]
    print('Quest 11369, G4,',text[48+a[26]],'in both questData copies. Three matching native G4 references.')
    # Decode the new IDs from the unchanged v4 item text package.
    db=read(NX+'mhgu_de/tundra.bin')
    ptr=struct.unpack_from('<4sII',db,56)
    assert ptr[0]==b'TXTA'
    b=db[ptr[1]:ptr[1]+ptr[2]]
    keys={}
    for i in range(u(b,0)):
        key,start,count,off=struct.unpack_from('<4I',b,4+i*16)
        if b[key:].split(b'\0')[0]==b'itemData':
            keys.update({(start+j)//2:b[u(b,off+j*4):].split(b'\0')[0].decode() for j in range(0,count,2)})
    assert set(keys)==MATERIALS and keys[MO]=='Cloudy Moonshard'
    print('Validated names in active v4 package:',', '.join(keys.values()))
    for path in src.namelist():
        if path.endswith('.qdl') and path!=ROOT+LINK:
            payload=src.read(path)
            assert not any(n.encode() in payload for n in POOLS)
    entries=list(arc(read(QUEST)))
    assert entries[-9][0].endswith('questLink_0011369') and entries[-1][0].endswith('questData_0011369')
    def other(blob):return [(n,t,b) for n,t,b in arc(blob) if not n.startswith(('quest/rem/','loc/quest/questLink/','loc/quest/questData/'))]
    assert other(old(QUEST))==other(read(QUEST))
    qdl=read(LINK)
    assert qdl[:168]==old(LINK)[:168] and qdl[268:]==old(LINK)[268:]
    reward={n.split('/')[-1]:d for n,t,d in entries if n.startswith('quest/rem/')}
    assert set(reward)==set(SLOTS)
    for j,k in enumerate(SLOTS):
        name=qdl[172+j*20:188+j*20].split(b'\0')[0].decode()
        assert name==k
        d=reward[name]
        if j==3:
            assert not any(d[8:])
            continue
        assert len(d)==184 and d[8]==(3 if j==2 else 1) and not any(d[10:24])
        lines=[struct.unpack_from('<HBB',d,24+4*i) for i in range(d[9])]
        assert lines==POOLS[k][1] and sum(p for _,_,p in lines)==100
        assert all(it in MATERIALS and qty>0 and chance>0 for it,qty,chance in lines)
        assert d[24+4*len(lines):28+4*len(lines)]==b'\0\0\0\xff'
        if j!=2:assert {it for it,_,_ in lines}==MATERIALS
    print('All active quest reward rows give only Lucent materials. All 15 resource links resolve, 7 language files unchanged.')

def check_record(data):
    assert len(data)==468 and struct.unpack_from('<H',data,4)[0]==37
    assert list(data[6:10])==[10,20,30,40] and not any(data[10:24])
    assert list(data[24:28])==[6,4,6,3] and not any(data[28:42])
    o=42
    for count in data[24:28]:
        lines=[struct.unpack_from('<BBH',data,o+4*i) for i in range(count)]
        assert sum(p for p,n,k in lines)==100 and all(n and k in MATERIALS and p for p,n,k in lines)
        o+=4*count
        assert data[o:o+4]==b'\xff\0\0\0'
        o+=4
    assert not any(data[o:])
def check_module(b,old,gu):
    assert len(b)==len(old)
    changed={i for i,(x,y) in enumerate(zip(old,b)) if x!=y}
    allowed=set(range(256+CALL,260+CALL))|set(range(256+HOOK,256+HOOK+104))|set(range(256+RECORD,256+RECORD+468))
    assert changed-allowed==set(range(0xa0,0xc0))
    for image in (old,b):assert image[0xa0:0xc0]==sha256(image[256:256+0x184000]).digest()
    check_record(b[256+RECORD:256+RECORD+468])
    s=sim.Sim(b)
    s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    # Stop where v4's native handler begins. Mark it to confirm dispatch.
    s.stub(sim.M+DEFAULT,'movw r1,#0x1234\n str r1,[r0]\n mov r0,#1')
    ordinary=0x1234
    lucent=sim.M+RECORD
    assert bytes(s.u.mem_read(lucent,468))==bui(gu)
    def result(q,monster,rank=4,live=0):
        s.put(sim.MGR+0xe0,q)
        s.put(sim.G+0x188ad90+0xa8,sim.ACT if live else 0)
        s.put(sim.ACT+0xd68,live)
        s.put(sim.MGR+0xa4,sim.REC if rank is not None else 0)
        s.put(sim.REC+44,rank or 0)
        s.u.reg_write(UC_ARM_REG_R1,monster)
        return s.call(0x10e87c,sim.MGR)
    assert result(Q,37)==lucent
    assert result(11216,37)==ordinary
    assert result(11216,37,4,Q)==lucent
    assert result(Q,37,4,11216)==ordinary
    for k in (0,1,2,3,None):assert result(Q,37,k)==ordinary
    for monster in (0,32,36,38,0x425):assert result(Q,monster)==ordinary
    for q in (0,11153,11216,11368,11370,11405,11456):assert result(q,37)==ordinary
    assert result(Q,37)==lucent
    print('22 simulated result lookups passed including consecutive hunts, both quest ID paths, other ranks and monsters.')
