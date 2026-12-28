"""Run the ARM code in the patch with simulated MHGU UI and file services."""
from collections import defaultdict
from struct import iter_unpack, pack, unpack_from
import sys,zlib
from pathlib import Path
from zipfile import ZipFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
import patch11 as b

M,U,G=0x100000,0x400000,0x600000
END,SP=U+0x80000,U+0xf0000
frame,ui,slots,Q,PAD=U+0x100,U+0x2000,U+0x5000,U+0x20000,U+0x30000
cache=M+0x2504e4
def module(ns):
    global c
    c=Uc(UC_ARCH_ARM,UC_MODE_ARM)
    c.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A15)
    c.mem_map(M,0x300000)
    c.mem_map(U,0x100000)
    c.mem_map(G,0x2200000)
    c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for j in range(3):
        o,va,n=unpack_from('<3I',ns,16+16*j)
        c.mem_write(M+va,ns[o:o+n])
    dyn=M+12+get(M+16)
    tags=dict(iter_unpack('<II',c.mem_read(dyn,88)))
    for a,t in iter_unpack('<II',c.mem_read(M+tags[17],tags[18])):
        assert t==23
        put(M+a,M+get(M+a))
    put(M+0x1b1000,G)
    put(G+0x188ad90,Q)
    put(G+0x188c670,PAD)
    put(M+get(M+0x48ef0)+0x48ea8+8,1)
    stub(G+0x384848)
    stub(M+0x49538)
    stub(M+0xec2c)
    stub(M+0x2deb0)  # unrelated teardown past existing context reset
def put(a,n):c.mem_write(a,pack('<I',n))
def get(a):return int.from_bytes(c.mem_read(a,4),'little')
def stub(a,code=''):c.mem_write(a,b.asm(a,(code+';' if code else '')+'bx lr'))
def call(offset,arg):
    regs=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
    before=[c.reg_read(r)for r in regs]
    for r,n in ((UC_ARM_REG_LR,END),(UC_ARM_REG_SP,SP),(UC_ARM_REG_R0,arg)):
        c.reg_write(r,n)
    try:c.emu_start(M+offset,END,count=150000)
    except Exception:
        print('While calling',hex(offset),'at',hex(c.reg_read(UC_ARM_REG_PC)))
        raise
    assert c.reg_read(UC_ARM_REG_PC)==END and c.reg_read(UC_ARM_REG_SP)==SP
    assert before==[c.reg_read(r)for r in regs]
    return c.reg_read(UC_ARM_REG_R0)

def start(q):
    if not q:
        put(frame,U+0x10000)
        call(0x178a00,frame)
        assert not get(cache)
    put(Q+0xe0,q)
    put(frame,G+0x175332c)
    call(0x48ea4,frame)
    assert get(frame)==M+0x22f518 and get(cache)==q,(q,hex(get(frame)),get(cache))
    put(Q+0xe0,0)
def page(i):
    put(ui+0x3c,i)
    put(ui+0x44,2)
    call(0x48ff4,ui)
def fill(rows):
    for n in range(2,7):
        a=slots+512*n
        put(ui+0x5c+8*(n-2),a)
        put(ui+0x60+8*(n-2),len(rows))
        c.mem_write(a,b''.join(pack('<HH',*r)for r in rows))
def check(n,expected):
    a=slots+512*n
    got=list(iter_unpack('<HH',c.mem_read(a,len(expected)*4)))
    assert got==expected,(get(cache),n,got,expected)
def test_frames():
    byq=defaultdict(dict)
    for rule in b.DB['rules']:
        assert rule['items']==sorted(rule['items'])
        for q in rule['quests']:
            for src,dst in rule['items']:
                assert src not in byq[q]
                byq[q][src]=dst
    for q,conversions in byq.items():
        assert set(conversions).isdisjoint(conversions.values())
        start(q)
        old=[(v,i%99+1) for i,v in enumerate(sorted(conversions))]
        new=[(conversions[v],n)for v,n in old]
        x=old[0][0]
        controls=[(0,0),(0,4),(x,0),(x,100),(65535,2),(1,99),(50,2)]
        old+=controls
        new+=controls
        assert len(old)<=64
        fill(old)
        for i in [2,3,6,11]:
            page(i)
            for j in range(2,7):check(j,old)
        for i in (4,5):
            page(i)
            page(i)
            for j in range(2,7):check(j,new if 4<=j<=i else old)
    print('PASS',len(byq),'quest IDs,',sum(len(r['items'])for r in b.DB['rules']),'rule pairs. Both buddy pages, repeated frames, off-page isolation, counts and empty slots.')
    raw=[(1119,2),(1122,1),(1129,3),(1132,1),(1134,2),(1135,1),(50,5)]
    for q,expected in [(11294,[3280,3281,3282,3283,1134,1135,50]),(11369,[3258,3259,3260,3261,3259,3263,50]),(11340,None),(11296,None),(0,None),(11294,[3280,3281,3282,3283,1134,1135,50])]:
        start(q)
        fill(raw)
        page(4)
        check(4,raw if not expected else [(j,n)for j,(_,n) in zip(expected,raw)])
        check(5,raw)
    for q,actor in b.DB['ambiguous']:
        start(q)
        keys=sorted({s for row in b.DB['rules'] if row['actor']==actor for s,d in row['items']})
        rows=[(i,1)for i in keys]
        if rows:
            fill(rows)
            page(4)
            check(4,rows)
    print('PASS Green, Lucent, unrelated and absent quest contexts. Mixed hunt exclusions checked.')
    start(11294)
    fill(raw)
    for n in [0,65,0xffffffff]:
        put(ui+0x70,n)
        page(4)
        check(4,raw)
    for a in [0,2,0x6001]:
        put(ui+0x6c,a)
        put(ui+0x70,1)
        page(4)
    fill([(0,0)])
    # Simulate a list filled inside the game's update.
    def fill_during(c,pc,size,data):
        put(get(ui+0x6c),(7<<16)|1119)
    hk=c.hook_add(UC_HOOK_CODE,fill_during,begin=G+0x384848,end=G+0x384848)
    c.ctl_flush_tb()
    page(4)
    c.hook_del(hk)
    c.ctl_flush_tb()
    check(4,[(3280,7)])
    print('PASS Late population and malformed list safeguards.')
    sent=[]
    stub(G+0x194228,'movw r0,#0; movt r0,#0x47')
    stub(G+0x199390,'mov r0,#1')
    stub(G+0x38a2dc,'mov r0,#0; str r0,[r1]')
    def receive(c,pc,size,data):
        sent.append(unpack_from('<HH',c.mem_read(c.reg_read(UC_ARM_REG_R1),4)))
    c.hook_add(UC_HOOK_CODE,receive,begin=G+0x38a2dc,end=G+0x38a2dc)
    fill([(1119,3),(1134,1),(50,2)])
    put(PAD+0x6bfc,8)
    page(4)
    put(PAD+0x6bfc,0)
    page(5)
    assert sent==[(3280,3),(1134,1),(50,2)]*2,sent
    print('PASS Existing + shortcut sent the converted IDs and original quantities to the simulated box on both pages.')

def test_lookup():
    mgr=U+0x50000
    virt=U+0x60000
    fake=U+0x70000
    put(G+0x2126a64,mgr)
    put(mgr,mgr+0x80)
    put(mgr+0x80+0x38,virt)
    stub(virt,'str r2,[r0,#8]; str r3,[r0,#12]; ldr r0,[r0,#4]')
    stub(M+0x173360,'mov r0,#73')
    for q,src,dst in b.DB['routes']:
        assert dst in b.DB['tables']
        for live,remembered,typ,k,handle,should,found in [
          (q,0,b.HAGI,src,fake,True,True),(0,q,b.HAGI,src,fake,True,True),
          (q,0,b.HAGI,src,0,True,False),(q,0,1,src,fake,False,False),
          (q,0,b.HAGI,dst,fake,False,False),(11296,q,b.HAGI,src,fake,False,False),
          (0,0,b.HAGI,src,fake,False,False)]:
            put(Q+0xe0,live)
            put(cache,remembered)
            put(frame,0x5678)
            put(frame+4,123)
            loc=G+0x15a0ce0+123*8
            put(loc,b.crc(k));put(loc+4,typ)
            put(mgr+4,handle);put(mgr+8,0);put(mgr+12,0)
            rc=call(b.LOOKUP,frame)
            assert get(mgr+8)==(b.crc(dst)if should else 0) and get(mgr+12)==(b.HAGI if should else 0)
            assert (rc,get(frame))==((1,fake)if found else(73,0x5678))
    print('PASS',len(b.DB['routes']),'resource aliases with live and cached quest IDs, unavailable tables, unrelated keys, types and quests.')

def main(file,prior=None):
    if not __debug__:raise RuntimeError('Run with assertions enabled.')
    with ZipFile(file) as z:
        assert z.testzip() is None and z.namelist()==[b.RUNTIME,b.RESULT,b.GREEN]
        ns=z.read(b.RUNTIME)
        res=z.read(b.RESULT)
        green=z.read(b.GREEN)
    b.validate(ns)
    if prior:
        prior=Path(prior)
        if prior.is_dir():prior/=b.RUNTIME
        assert ns==b.runtime(prior.read_bytes())
    entries=b.directory(res)
    assert len(entries)==979+len(b.DB['tables'])
    for k,spec in b.DB['tables'].items():
        off,n,size=entries[k,b.HAGI]
        data=zlib.decompress(res[off:off+n])
        assert size==len(data)==346 and b.digest(data)==spec.get('result_sha',spec['sha'])
        if k==b.GREEN_KEY:
            assert [unpack_from('<BBH',data,i)for i in (46,78)]==[(2,1,1135),(1,1,1135)]
    for offset in (62,110):
        assert unpack_from('<BBH',ns,256+0x181200+offset)==(4,1,1135)
    records=b.directory(green)
    for tail,chance in [('a',4),('b',3)]:
        off,n,size=records[r'quest\rem\rem_s11294'+tail,b.REM]
        d=zlib.decompress(green[off:off+n])
        rows=list(iter_unpack('<HBB',d[24:24+4*d[9]]))
        assert sum(r[2]for r in rows)==100
        assert [row for row in rows if row[0]==1135]==[(1135,1,chance)]
        assert all(any(x[0]==n for x in rows) for n in range(3280,3284))
    print('PASS Nargacuga Mantle ID 1135 in both Green quest tables (4%, 3%), both bonus slots (4%) and private result data. Each quest pool totals 100%.')
    print('PASS ZIP integrity, module hashes,',len(b.DB['tables']),'loot payloads and all directory bounds.')
    module(ns)
    test_frames()
    test_lookup()
    print('Offline ARM tests. Native GU UI, box and resource services simulated. No live hunt or personal save used.')
if __name__=='__main__':main(*sys.argv[1:])
