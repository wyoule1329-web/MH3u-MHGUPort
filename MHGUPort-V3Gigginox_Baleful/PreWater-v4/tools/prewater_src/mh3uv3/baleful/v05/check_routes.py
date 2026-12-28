"""Run the v4 and v5 loader and v5 native resource hook on simulated MHGU 1.4 memory."""
from siegecheck import machine, quest, w, u, stop, base, mem, main, fr, sp, d, UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_SP
from isolate import read_v4, MODULE, REG, BAL, ZIP
from arcpack import read
from manifest import resources, manifest, dependencies, key
from struct import pack,unpack_from
from zipfile import ZipFile
from pathlib import Path
from hashlib import sha256
import sys
Q=(11162,11163)
PRIVATE=(0xc03,0xd03)
native_table=main+0x15a0ce0
manager=mem+0x10000
vtable=manager+512
lookup=mem+0x16000
early=base+0x182500
def arch(c,live,posted,src):
    quest(c,live,posted)
    w(c,fr+4,src|0x12340000)
    c.reg_write(UC_ARM_REG_R0,fr)
    stop(c,base+0x28c,[base+0x290,base+0xe0d8])
    assert c.reg_read(UC_ARM_REG_SP)==sp
    assert u(c,fr+4)>>16==0x1234
    return u(c,fr+4)&65535

def find(c,fileid,native,cache):
    w(c,fr,0x1234abcd)
    w(c,fr+4,fileid)
    if native is not None:
        c.mem_write(native_table+fileid*8,pack('<II',*native))
    c.reg_write(UC_ARM_REG_R0,fr)
    e=stop(c,base+0x7ac,[early,lookup,base+0x7b0])
    request=None
    if e==lookup:
        r0,r1,r2,r3=[c.reg_read(UC_ARM_REG_R0+i) for i in range(4)]
        assert (r0,r1)==(manager,lookup) and c.reg_read(UC_ARM_REG_SP)%8==0
        request=r2,r3
        c.reg_write(UC_ARM_REG_R0,cache.get(request,0))
        for r in (1,2,3,12):c.reg_write(UC_ARM_REG_R0+r,0xbaadf00d)
        e=stop(c,c.reg_read(UC_ARM_REG_LR),[early,base+0x7b0])
    assert c.reg_read(UC_ARM_REG_SP)==sp and u(c,fr+4)==fileid
    if e==early:
        assert u(c,fr)==0x1234abcd and c.reg_read(UC_ARM_REG_R0)==fr
        return request,None
    assert c.reg_read(UC_ARM_REG_R0)==1
    return request,u(c,fr)

def test(v4):
    old=read_v4(v4)
    with ZipFile(Path('dist')/ZIP) as z:
        assert z.testzip() is None and set(z.namelist())==set(old) and len(z.namelist())==3
        new={k:z.read(k)for k in old}
        assert d==new[MODULE] and all(new[k]==(Path('Patch')/k).read_bytes()for k in new)
    orig=[read(old[k])[1] for k in (REG,BAL)]
    final=[read(new[k])[1] for k in (REG,BAL)]
    tables=[resources(new[k])for k in (REG,BAL)]
    def differences(pair):
        x,y=pair
        return {k for k in x.keys()&y.keys() if x[k][2]!=y[k][2]}
    assert len(differences([resources(old[k])for k in (REG,BAL)]))==31
    assert not differences(tables)
    assert len(tables[0].keys()&tables[1].keys())==612
    routes=[]
    for j in range(2):
        staged={};changed=[]
        for i,((a,t,x),(b,s,y)) in enumerate(zip(orig[j],final[j])):
            assert t==s and len(x)==len(y)
            if a!=b:
                staged[i]=key(a,t),key(b,t)
                assert key(b,t) not in tables[1-j] and key(a,t) not in tables[j]
            if x!=y:changed.append(i)
        assert len(staged)==41
        assert changed==[64,214,400,419,451,538,549,648,649],changed
        for i in changed[:-1]:
            raw=final[j][i][2]
            for n in sorted(staged,key=lambda n:-len(final[j][n][0])):
                raw=raw.replace(final[j][n][0].encode(),orig[j][n][0].encode())
            assert raw==orig[j][i][2]
        o=manifest(orig[j][649][2]); m=manifest(final[j][649][2])
        assert len(m)==428 and m==[dict(staged.values()).get(k,k) for k in o]
        assert set(m)<=tables[j].keys()
        before=resources(old[(REG,BAL)[j]])
        assert dependencies(tables[j],m)==dependencies(before,o) and not dependencies(tables[j],m)[1]
        assert dependencies(tables[j],tables[j])==dependencies(before,before) and not dependencies(tables[j],tables[j])[1]
        print("PASS",Q[j],dependencies(tables[j],tables[j])[0],"resource references and",dependencies(tables[j],m)[0],"within the projectile list")
        routes.append(staged)
    assert routes[0].keys()==routes[1].keys()
    print('PASS No differing data under any of 612 remaining shared keys. Only 8 reference-bearing records and the shell index changed payloads per monster.')
    c=machine(old[MODULE])
    assert arch(c,11162,11163,3)==0xd03 and arch(c,11162,0,0xd03)==0xd03
    print('REPRO v4 selected Baleful with live 11162 and posted 11163, or retained an incoming 0xd03 on live 11162.')
    total=0
    for seq in ((0,1,0,0,1),(1,0,1,1,0)):
        c=machine()
        c.mem_map(main+0x2126000,4096)
        w(c,main+0x2126a64,manager);w(c,manager,vtable);w(c,vtable+56,lookup)
        cache={};last=0
        for j in seq:
            q=Q[j]
            for live,posted in ((q,0),(q,q),(0,q),(q,last),(q,Q[1-j])):
                for incoming in (3,0xc03,0xd03):
                    assert arch(c,live,posted,incoming)==PRIVATE[j]
                    total+=1
                # First one wins, irrespective of load order. Retain all entries.
                for k,(i,name,blob) in tables[j].items():
                    cache.setdefault(k,mem+0x20000+j*0x10000+i*4)
                for i,(native,private) in routes[j].items():
                    address=mem+0x20000+j*0x10000+i*4
                    assert find(c,0x100+i,native,cache)==(private,address),(j,i)
                native,private=routes[j][6]
                assert find(c,1,native,cache)==(private,cache[private])
                assert find(c,0x106d0,native,cache)==(private,cache[private])
                for k in ((native[0],0x11111111),(1,native[1]),key(*orig[0][9][:2])):
                    assert find(c,1,k,cache)==(None,None)
                assert find(c,1,native,{})==(private,None)
                w(c,main+0x2126a64,0)
                assert find(c,1,native,cache)==(None,None)
                w(c,main+0x2126a64,manager)
                for n in (0,0x106d1,0xffffffff):
                    assert find(c,n,None,cache)==(None,None)
            last=q
        for q,p in ((0,0),(11208,0),(11159,0),(11160,0),(11161,0),(11162,11208),(11163,11208)):
            for src in (3,0xc03,0xd03,0x103):
                assert arch(c,q,p,src)==src
            assert find(c,1,routes[0][6][0],cache)==(None,None)
        for q in Q:
            for src in (0x103,0x102c,0x1c2c,0x11):
                assert arch(c,q,0,src)==src
    print('PASS',total,'ARM archive selections and',total//3*41,'private resource selections across both orders, retained cache, repeat, stale and posted-only cases.')
    print('PASS Unrelated quests, native Khezu, Red Khezu, Giggi, file ID bounds, missing manager or key, wrong hash and wrong type pass through.')
if __name__=='__main__':test(Path(sys.argv[1]))
