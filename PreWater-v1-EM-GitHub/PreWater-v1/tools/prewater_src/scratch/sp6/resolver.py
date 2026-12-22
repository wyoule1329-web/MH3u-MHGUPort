from sim import *
import zlib, roster as rs, extras as ex,huntroutes as h
from fields import NX
from port import arc
def setup(raw,old):
    s=Sim(raw)
    for j,mon in enumerate((32,44,56)):
        s.put(G+0x1597ea4+8*j,mon);s.put(G+0x1597ea8+8*j,10+j);s.put(G+0x1732a68+4*(10+j),A+0x90000+256*j)
        for k in (40,42,43,44):s.put(A+0x90000+256*j+4*k,mon*100+k)
    s.put(G+0x188ca48,ACT);s.put(ACT+0x48,5)
    s.u.mem_map((G+0x2126a64)&~4095,4096)
    s.put(G+0x2126a64,TABLE);s.put(TABLE,TABLE+0x80)
    s.put(TABLE+0x80+0x38,A+0x55000)
    s.stub(A+0x55000,'str r2,[r0,#4]\nstr r3,[r0,#8]\nmov r0,#1')
    mapping={11278:(None,'great_jaggi'),11281:(26,'pink_rathian'),11282:(None,'azure_rathalos'),
      11285:(37,'brute_tigrex'),11286:(8,'monoblos'),11287:(None,'white_monoblos'),
      11288:(11,'desert_seltas'),11289:(1,'tigerstripe_zamtrios'),11292:(14,'black_diablos')}
    ids={11279:(5640,5642,5643),11280:(4440,4442,4443),11283:(3240,31470,31471),
         11284:(32508,32510,32511),11290:(30696,30698,30699),11291:(33901,33903,33904)}
    for q,(i,kind) in mapping.items():
        b=old('mhgu_de/'+kind+'.bin')
        pos=struct.unpack_from('<I',b,b.index(b'FILE')+4)[0]+8
        if i is not None:s.u.mem_write(M+0x1be7a8+i*204,b[pos:pos+204])
        ids[q]=tuple(struct.unpack_from('<I',b,pos+j*4)[0] for j in (40,42,43))
    return s,ids
def check_files(raw,old,read):
    s,ids=setup(raw,old)
    rows={(n,t) for n,t,b in arc(read('loc/arc/stage/map_com/m40.arc'))}
    wrong=[]
    for q in sorted(rs.SPEC):
        m=ex.actor(rs.SPEC[q][0])
        key=ex.KEYS[m] if m in ex.KEYS else next(k for k,v in h.MONSTERS.items() if v==m)
        s.put(MGR+0xe0,q)
        for fid,(name,t) in zip(ids[q],ex.TYPES.items()):
            path=f'enemy/{name}/{key}_m32'
            assert (path,t) in rows
            x=zlib.crc32(path.replace('/','\\').encode())^0xffffffff
            s.put(R,0);s.put(R+4,fid);s.put(TABLE+4,0);s.put(TABLE+8,0)
            ret=s.call(0x112c0)
            if (ret,s.get(R),s.get(TABLE+4),s.get(TABLE+8))!=(1,1,x,t):
                wrong.append((q,name))
    print('unresolved',len(wrong),wrong)
    return wrong
