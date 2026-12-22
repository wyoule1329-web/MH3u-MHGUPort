"""Read the release ZIP. Run original stage tests against the overlaid data."""
from v4 import *
import io,walk,assess,verify3,validate2,sim as s,xfs
patch=zipfile.ZipFile(UPDATE)
def fetch(path):
    if ROOT+path in patch.NameToInfo:return patch.read(ROOT+path)
    return v3(path)
def checks():
    # Isolate walk.movement from other quests added to the player's game.
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for n in [f.SUB,COM,NX+f'loc/arc/quest/q{HUNT:07}.arc',NX+f'loc/arc/quest/q{PEAK:07}.arc']:
            z.writestr(ROOT+n,fetch(n))
    walk.PACK=stream
    walk.movement()
def actors():
    files={n[len(ROOT):]:fetch(n[len(ROOT):])for n in Z.namelist()}
    raw=files[f.SUB]
    assess.run(raw)
    verify3.hud(raw)
    validate2.exercise(raw,files[f.IPS])
    assess.quests(files)
    for m in [45,56]:assess.actor(m,files)
def courier_test():
    raw=fetch(f.SUB)
    x=s.Sim(raw)
    ptr=s.G+0x2126a64
    x.u.mem_map(ptr&~4095,4096)
    x.put(ptr,s.TABLE)
    x.put(s.TABLE,s.TABLE+0x80)
    x.put(s.TABLE+0xb8,s.A+0x55000)
    x.stub(s.A+0x55000,'str r2,[r0,#4]\nstr r3,[r0,#8]\nmov r0,#1')
    x.stub(s.M+0x110a0,'mov r0,#0')
    orig=crc(ORIG)
    def attempt(q,path=orig,t=CAT,fid=0x8730,missing=False):
        if 0<fid<=0x106d0:
            x.put(s.G+0x15a0ce0+8*fid,path)
            x.put(s.G+0x15a0ce0+8*fid+4,t)
        x.put(s.MGR+0xe0,q)
        x.put(s.R,999);x.put(s.R+4,fid)
        x.put(s.TABLE+4,0);x.put(s.TABLE+8,0)
        ok=not missing and (q==11197 or 11263<=q<=11276) and t==CAT and path==orig and 0<fid<=0x106d0
        value=x.call(HANDLER)
        assert value==int(ok) and x.get(s.R)==(1 if ok else 999),(q,value,x.get(s.R))
        if ok:assert (x.get(s.TABLE+4),x.get(s.TABLE+8))==(crc(PRIVATE),CAT)
    for q in [0,11197,11199,11198,11262,*range(11263,11279),11292]:
        attempt(q)
        attempt(q,t=0)
        attempt(q,path=crc(NY+'08'))
    for k in [1,0,0x106d0,0x106d1,0xffffffff]:attempt(HUNT,fid=k)
    x.put(ptr,0);attempt(HUNT,missing=True)
    x.put(ptr,s.TABLE);x.put(s.TABLE+0xb8,s.A+0x55100);x.stub(s.A+0x55100,'mov r0,#0');attempt(HUNT,missing=True)
    print('Courier selection passed for the tour and 14 hunts, adjacent IDs, other paths/types, absent resources and missing manager.')

def model(blob):
    return mod.parse(next(d for n,t,d in arc(blob)if t==MOD))
def fits():
    inventory=list(dict.fromkeys(Merge().namelist()+Z.namelist()))
    ids=[p[len(ROOT):]for p in inventory if re.search(r'/arc/player/com/[mf]/\d+/(leg|wst)\.arc$',p)]
    bad=[]
    for path in ids:
        old=model(v3(path))
        if any(k['index']==13 and k['parent']==255 for k in old['bone_list']):bad.append(path)
    assert set(bad)==set(ARMOR)
    touched=0
    for p in ARMOR:
        original=list(arc(v3(p)));fixed=list(arc(fetch(p)))
        assert len(original)==len(fixed)
        for (n,t,b),(nn,tt,d) in zip(original,fixed):
            assert (n,t)==(nn,tt)
            if t!=MOD:assert d==b;continue
            assert len(d)==len(b) and sum(x!=y for x,y in zip(b,d))==3
            m=mod.parse(d)
            orig=mod.parse(b)
            assert m['vb']==orig['vb'] and m['ib']==orig['ib']
            assert m['local']==orig['local'] and m['invbind']==orig['invbind']
            def parents(g):
                a=g['bone_list']
                return {k['index']:255 if k['parent']==255 else a[k['parent']]['index']for k in a}
            ref=model((gu/re.sub('/[0-9]+/','/533/',p[len(NX):])).read_bytes())
            tags=parents(m)
            assert 13 not in tags and tags[0]==255
            assert all(tags[bone]==parents(ref)[bone] for bone in [0,14,15,17,18]+([16,19]if p.endswith('leg.arc')else []))
            assert m['remap'][13]==255 and m['bone_list'][m['remap'][0]]['index']==0
            for x in m['mesh_list']:
                if x['stride']!=28:continue
                vv=np.frombuffer(m['vb'],'u1',x['numVertices']*28,x['streamOff']+28*x['vertexStart']).reshape(-1,28)
                g=vv[:,16:20]
                assert g.max()<len(m['bone_list'])
                w=np.c_[vv[:,6:8].copy().view('<i2')/32767,vv[:,24:].copy().view('<f2').astype(float)]
                w=np.c_[w,1-w.sum(1)]
                touched+=np.count_nonzero(((g==m['remap'][0])&(w>.001)).any(1))
    print(len(ids),'waist/leg archives checked.',len(ARMOR),'hip mappings corrected,',touched,'visible vertices with hip weight. Geometry, textures and local transforms unchanged.')
def parts():
    for path,donor,pairs in [(WROGGI,'em085_02',[(3,4,1,11)]),(PURPLE,'em047_00',[(2,7,101,4),(3,8,102,6),(4,9,103,8)])]:
        rows=list(arc(fetch(path)))
        native={(n,t):d for n,t,d in mon(donor)}
        model=mod.parse(next(b for n,t,b in rows if n.startswith('enemy/') and t==MOD and n.endswith(donor)))
        states=next(xfs.parse(b)['mPartsVisibleGroupList']['mpArray']for n,t,b in rows if t==0x7cd0e77e)
        def state(i):return {a['パーツ番号']:a['描画']for a in v.arr(states[i],'mPartsVisibleInfo')}
        groups={x['group']for x in model['mesh_list']if x['numVertices'] and x['numIndices']}
        for whole,broken,a,b in pairs:
            assert a in groups and b in groups
            assert [state(i)[j] for i in (whole,broken)for j in (a,b)]==[1,0,0,1]
        for n,t,b in rows:
            if t in (0x7cd0e77e,0x1bbc291e):assert b==native[n,t]
            if n.endswith('_dttune'):assert b[:140]==native[n,t][:140] and f.h(b,60)>0
        if path==PURPLE:
            assert any(n.endswith('_tail') and t==MOD for n,t,b in rows)
            assert fetch(PURPLE)==v3(PURPLE)
        else:
            def main(blob):return mod.parse(next(b for n,t,b in arc(blob)if n.startswith('enemy/')and t==MOD))
            old=main(v3(WROGGI))
            assert old['local']==model['local'] and old['invbind']==model['invbind']
            def streams(m):
                for x in m['mesh_list']:
                    if x['group']==11:continue
                    i=x['vertexStart'];j=x['indexStart']
                    yield m['vb'][28*i:28*(i+x['numVertices'])],tuple(int(k)-i if k!=65535 else -1 for k in np.frombuffer(m['ib'],'<u2',x['numIndices']+1,2*j))
            assert list(streams(old))==list(streams(model))
            hits=next(d for n,t,d in rows if n.endswith('_bodydata'))
            original=next(d for n,t,d in arc(v3(WROGGI)) if n.endswith('_bodydata'))
            src=next(d for n,t,d in mon(45) if n.endswith('/em_body00'))
            assert hits[104:]==original[104:]
            for off in (16,60):
                assert hits[off+6:off+16]==original[off+6:off+16]
                assert f.h(hits,off) in {b['index']for b in model['bone_list']}
                assert struct.unpack_from('<H2xH10x7f',hits,off)==struct.unpack_from('>H2xH10x7f',src,off)
        print(donor,'verified intact and damaged groups',[(a,b)for _,_,a,b in pairs])
def misty():
    rows=list(arc(fetch(PURPLE)))
    ref={(n,t):d for n,t,d in mon('em047_00')}
    data={t:b for n,t,b in rows if t in v.TYPES.values()}
    assert len(data)==5
    for n,t,d in rows:
        if t in data:assert d==ref[n,t]
    def areas(name):return [x for x in xfs.walk(xfs.parse(data[v.TYPES[name]]))if x.get('mMapNo')==4]
    b=data[v.TYPES['map_info']]
    o=12+86*4
    assert struct.unpack_from('<4H',b,o)==(496,64,256,0)
    timers={i:struct.unpack_from('<3H',b,o+8+i*6)for i in range(13)if f.h(b,o+8+i*6)}
    assert set(timers)==set(range(4,9)) and min(map(min,timers.values()))>0
    cost=v.arr(areas('area_link')[0])
    traffic=set()
    for h in areas('area_select'):
        a=h['mAreaNo']
        for row in v.arr(h):
            choices=[(row[f'Next{j}Area'],row[f'Next{j}Rand'])for j in range(1,5)if row[f'Next{j}Area']!=255]
            assert sum(p for dest,p in choices)==100
            for dest,p in choices:
                assert dest in timers and cost[a][f'A{dest:02}']==1 and cost[dest][f'A{a:02}']==1
                if row['Status']==0:traffic.add((a,dest))
    assert {a for a,b in traffic}==set(timers)
    for start in timers:
        seen={start}
        for _ in timers:seen.update({b for a,b in traffic if a in seen})
        assert set(range(4,8))<=seen
    print('Misty Peaks native movement resources verified. Normal directed moves',sorted(traffic),'timer triplets',timers)
def camp_check():
    old=list(arc(v3(COM)))
    changed=list(arc(fetch(COM)))
    assert old==changed[:-1] and changed[-1][:2]==(PRIVATE,CAT)
    route=changed[-1][-1]
    # Check the vertical cross-section against all walls, including player walls.
    tri=fields.geom(0,True)[0]
    def distance(p,height):
        a=tri;b=tri[:,[1,2,0]]
        mask=(a[:,:,1]>p[1]+height)!=(b[:,:,1]>p[1]+height)
        x=a[mask];d=b[mask]-x
        cut=(x+d*((p[1]+height-x[:,1])/d[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
        x=cut[:,0];d=cut[:,1]-x
        s=np.clip(-(x*d).sum(1)/np.maximum(.0001,(d*d).sum(1)),0,1)
        return min(np.linalg.norm(x+d*s[:,None],axis=1),default=999.)
    pts=[np.array(struct.unpack_from('<3f',route,30+22*i))for i in range(6)]
    values=[]
    for a,b in zip(pts,pts[1:]):
        for pt in np.linspace(a,b,41):
            assert abs(fields.floor(0,pt)-pt[1])<12
            values.extend(distance(pt,h)for h in (30,55,85))
    assert min(values)>110
    sis=next(b for n,t,b in changed if n.endswith('m05a00d-info')and t==0x65375d5)
    blue=np.array(struct.unpack_from('<3f',sis,60))
    assert 450<np.linalg.norm((pts[0]-blue)[::2])<510
    rows=list(arc(fetch(CAMP)))
    different=[]
    for (n,t,b),(nn,tt,d) in zip(rows,arc(v3(CAMP)),strict=True):
        assert (n,t)==(nn,tt)
        if b==d:continue
        different.append(t)
        if t==MRL:
            for i in range(f.u(b,8)):
                before=material(d,i);after=material(b,i)
                if i not in (36,39):
                    assert before==after and d[before[13]:before[13]+before[2]]==b[after[13]:after[13]+after[2]]
                else:
                    assert after[1]==before[1] and after[3:5]==[0x62b2d186,0xb81391b9]
                    assert after[7]==0x8d908000 and f.u(b,after[13]+124)==f.u(d,before[13]+124)
        if t==MOD:
            m=mod.parse(b)
            assert sum(x!=y for x,y in zip(b,d))==3
            assert all(m['mesh_list'][i]['alpha']==0 for i in [49,52,57])
        if t==gusdl.T_SDL:
            tr=next(iter(gusdl.objects(gusdl.parse(b))))[-1]
            assert n.endswith('-a00') and all(tr[k]['values']==bytes(1) for k in ('Draw','Move'))
    assert sorted(different)==sorted([MRL,MOD,gusdl.T_SDL])
    print('Camp archives verified. Box interactions unchanged. 205 route samples at three heights. Minimum wall clearance',round(min(values)),'game units.')
def release():
    with zipfile.ZipFile(RESTORE) as back:
        assert patch.testzip() is None and back.testzip() is None
        assert set(patch.namelist())==set(back.namelist())=={ROOT+n for n in [*ARMOR,CAMP,COM,WROGGI,f.SUB]}
        assert len(patch.namelist())==len(back.namelist())==68
        for n in patch.namelist():
            assert back.read(n)==v3(n[len(ROOT):]) and back.read(n)!=patch.read(n)
    print('68/68 paths validated, both ZIP CRC checks passed, byte-for-byte V3 rollback confirmed.')
if __name__=='__main__':
    release()
    fits()
    parts()
    misty()
    camp_check()
    courier_test()
    actors()
    checks()
