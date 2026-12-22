from ship import *
from particlecheck import pel
import sim as s
from unicorn.arm_const import UC_ARM_REG_FPEXC,UC_ARM_REG_C1_C0_2
def outfits(files):
    class Overlay(Merge):
        def read(self,n):
            rel=n[len(ROOT):]
            return files[rel] if rel in files else get(rel)
    src=gear();dst=f.Data(Overlay(),gu,CAFE)
    assert dst.pool<1536*1024
    assert list(f.sections(files[f.TUNDRA]))[:-2]==list(f.sections(get(f.TUNDRA)))
    for key in dst.blocks:
        if len(dst.blocks[key])>len(src.blocks[key]):
            a,b=src.existing(key),dst.existing(key)
            assert b[:len(a)]==a and len(b)>len(a)
    assert dst.limits['monsterName']==293 and dst.limits['itemData']==2*(U+1)
    a=dst.existing('armorSeriesData');assert len(a)==1404
    assert [x[106] for x in a[-4:]]==[92,53,102,61]
    assert [x[106] for x in a[-4:]]==[a[i][106]for i in (786,787,821,822)]
    def mats(rec,start,kind):
        needed=set()
        for k in range(4):
            m,count,unlock=struct.unpack_from('<HBB',rec,start+4*k)
            assert count and m<=U and unlock==(2 if not k else 0)
            if m>=S:needed.add(m)
        assert needed and needed<=set(range(S if not kind else P,P if not kind else U+1))
        return needed
    needed=set()
    for k in range(5):
        for j,rec in enumerate(dst.existing(f'armorCreateA{k:02}')[-2:]):
            assert struct.unpack_from('<HH',rec)==(1400+2*j,1401+2*j)
            needed.update(mats(rec,10,j))
    for k,lines in LINES.items():
        key=f'weapon{k:02}';n=len(src.existing(key+'BaseData'))
        base=dst.existing(key+'BaseData')
        assert len(base)==n+2*len(lines) and len(dst.existing(key+'MsgData'))==len(base)
        for j,(typ,*_) in enumerate(lines):
            i=n+j*2
            recipe=dst.existing(f'weaponCreateW{k:02}')[-len(lines)+j]
            assert f.h(recipe,2)==i
            needed.update(mats(recipe,6,typ))
            assert base[i][-10:-8]==bytes([1,i+1]) and base[i+1][-10:-8]==bytes(2)
            for x in (i,i+1):
                levels=[a for a in dst.existing(key+'LevelData') if a[4]==x]
                assert len(levels)==1 and levels[0][5]==1
                if k!=10:assert base[x][17]==6 and f.h(levels[0],12)>0
                assert len([b for b in dst.existing(f'weaponProcessW{k:02}') if f.h(b)==x])==1
    assert needed==set(range(S,U+1))
    print('All 12 materials used. Armor and forge tables append without modifying existing rows. 20 armor pieces, 6 direct weapon recipes, 6 upgrades. Data pool slack',1536*1024-dst.pool)
def quests(files):
    seen=set()
    for q in POOLS:
        row=port.quest(files.__getitem__,q)
        archive=list(arc(files[NX+f'loc/arc/quest/q{q:07}.arc']))
        d=archive[-1][2];gw=q==HUNT
        assert (d[18],d[20],f.h(d,32),f.h(d,100),d[103])==((11,5,GW,85,0) if gw else (12,4,PL,47,0))
        if gw:
            assert struct.unpack_from('<BHH',d,41)==(1,SM,2)
            assert archive[2][2]==wildlife()
        else:
            assert archive[0][2]==quest(11246)[0][2] and archive[2][2]==quest(11246)[2][2]
        for n,t,b in archive:
            if '/rem/rem_v' in n:
                assert sum(b[27:27+4*b[9]:4])==100
                seen.update(f.h(b,24+4*i)for i in range(b[9]))
        print(row[:4], 'rank',d[18]-10,'start',DISPLAY[f.u(archive[0][2],12)] if gw else f.u(archive[0][2],12))
    assert set(range(S,U+1))<=seen
def run(raw):
    x=s.Sim(raw)
    assert x.table()==s.Sim(get(f.SUB)).table()+[(HUNT,65536),(PEAK,65536)]
    x=s.Sim(raw)
    x.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);x.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for j in range(3):
        start,_,n=struct.unpack_from('<III',raw,16+16*j)
        off=0xa0+32*j
        if any(raw[off:off+32]):assert raw[off:off+32]==sha256(raw[start:start+n]).digest()
    x.stub(s.G+0x3b2174,"str r1,[r4,#4]\nldr r0,[r4,#8]")
    y=s.Sim(get(f.SUB))
    y.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);y.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    count=0
    for q in (HUNT,PEAK,11156,11278,11246,11197,11369,11275,0,HUNT,PEAK):
        for z in [x,y]:z.put(s.MGR+0xe0,q)
        for typ,j in [(48,i) for i in (47,0x12f,GW,85,SM,0x1028,93,0x13371022,0x1d22)]+[(t,stage)for t in (49,54,55,56,58)for stage in (3,4,5)]:
            for z in [x,y]:
                z.put(s.R+8,typ);z.put(s.R+12,j);z.call(0x17a400)
            val=x.get(s.R+12);want=y.get(s.R+12)
            if q==HUNT:
                if typ!=48 and j==5:want=42
                if typ==48 and j&65535 in (85,GW,SM,0x1028):want=j&~0xf00|0xd00
            if q==PEAK and typ==48 and j==PL:want=0xd2f
            assert val==want,(q,typ,j,val,want)
            count+=1
        if q not in POOLS:continue
        for a,name in ([(GW,289),(85,289),(SM,290)] if q==HUNT else [(47,291)]):
            x.put(s.R+4,a);assert x.call(0x179000)==1 and x.get(s.R)==name
            if a==SM:continue
            x.put(s.R,s.ACT);x.put(s.ACT+164,s.REC);x.put(s.REC+44,4)
            assert x.call(0x179a00)==1
            p=x.get(s.R)
            assert x.u.mem_read(p,468)==bonus(45 if q==HUNT else 56)
        x.put(s.R,112);x.put(s.R+16,q%100);x.put(s.R+8,0)
        assert x.call(0x17ab00)==0 and 112-x.get(s.R+8)==(11 if q==HUNT else 12)
        x.put(s.R+8,q);x.put(s.R+4,s.ACT+0xa00)
        assert x.call(0x17a100)==1 and x.get(s.ACT+0xa04)==(11102 if q==HUNT else 11201)
    print('ARM quest registration, names, bonus groups, ranks, unlock anchors and',count,'path requests passed')
def actor(m,files):
    name=DONORS[m]
    rows=list(arc(files[NX+'arc/enemy/'+name[:-2]+'13.arc']))
    a={(n,t):b for n,t,b in rows};old={(n,t):b for n,t,b in mon(name)}
    assert len(a)==len(rows) and old.keys()<=a.keys()
    def data(s):return next(b for n,t,b in rows if n.endswith(s))
    if m in (45,48):
        b=next(b for n,t,b in rows if n.endswith('/'+name) and t==MOD)
        info=mod.parse(b);nb=info['bones'];offs=info['offsets']
        vb=np.frombuffer(b,'u1',f.u(b,24),offs['vb']).reshape(-1,28)
        assert vb[:,16:20].max()<nb and np.all(np.isfinite(vb[:,20:28].copy().view('<f2')))
        assert len(vb)==f.u(b,12)
        for j in range(f.h(b,8)):
            rec=struct.unpack_from('<HHIIIIIIIIBBHHHI',b,offs['meshes']+j*48)
            idx=np.frombuffer(b,'<u2',rec[8]+1,offs['ib']+rec[7]*2).reshape(-1,4)
            assert np.all(idx[:,3]==65535) and rec[13]<=idx[:,:3].min()<=idx[:,:3].max()<=rec[14]<len(vb)
        if m==45:
            src,jb,*_=bone.sk('em093_00')
            tags=list(np.frombuffer(b,'u1',24*nb,132).reshape(nb,24)[:,0])
            for j,k in enumerate(jb[:,0]):
                p=132+24*len(jb)+64*j;r=132+24*nb+64*tags.index(k)
                assert src[p:p+64]==b[r:r+64]
            assert len(jb)==34
            print('34 Great Jaggi bind transforms byte matched, six extra controller bones')
    else:
        assert all(old[k]==a[k]for k in old if k[1]==MOD)
    for n,t,b in rows:
        if b[:4]==b'LMT\0' or n.endswith('_cmdtbl') or '_sh0' in n or '_hit0' in n:assert old[n,t]==b
        if b[:4]==b'HDS\0':
            for i in range(16,len(b),56):
                if b[i+11]:assert b[i+16]==2 and b[i+24]>=25 and b[i+12]==1
        if n in ('effect/pel/em/em085_02u','effect/pel/em/em047_00u'):
            p=dict(pel(b))
            for j in ([25,26,31,61]if m==45 else [30,31,32,34]):
                fx=p[2,j][0];assert fx.startswith('effect/em/em016/') and (fx,0x6d5ae854) in a
    if m==45:assert any('shell01/'in n and b.startswith(b'HDS\0') for n,t,b in rows)
    carve=data('hagi_s4_'+name)
    got={f.h(carve,o+2)for o in range(26,len(carve),4)if carve[o] not in (0,255)}
    assert ({H,B,K} if m==45 else {S,D,F} if m==48 else {P,T,R})<=got
    src=next(b for n,t,b in mon(m)if n.endswith('em_status00'))
    o,p,k=(272,142,70)if m==56 else (208,140,20 if m==45 else 10)
    assert data('_dttune')[p:p+k]==src[o:o+k]
    print(NAMES[[45,48,56].index(m)],'resources',len(rows),'MH3U hitzones',k//10,'carve IDs',sorted(got))
def main():
    with zipfile.ZipFile(PACK)as z:
        assert not z.testzip()
        files={n[len(ROOT):]:z.read(n) for n in z.namelist()}
        assert len(files)==75 and all(n.startswith(ROOT)for n in z.namelist())
        assert set(files)&{n[len(ROOT):]for n in Merge().namelist()}=={f.SUB,f.IPS,f.TUNDRA,COM,NX+"mhgu_de/micon_sd.tex",NX+"mhgu_de/micon_hd.tex"}
        run(files[f.SUB]);quests(files);outfits(files)
        for m in DONORS:actor(m,files)
    print('Passed',PACK,sha256(PACK.read_bytes()).hexdigest())
if __name__=='__main__':main()
