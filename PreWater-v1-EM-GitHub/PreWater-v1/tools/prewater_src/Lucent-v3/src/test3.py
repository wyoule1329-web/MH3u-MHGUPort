import zipfile
import numpy as np
from forge import *
import test_runtime as sim
import test_tower as geom
import tower,sbc,mod

def obtained(raw):
    s=sim.Sim(raw)
    s.put(sim.G+0x1897f78,sim.TABLE)
    def call(fn,k):
        s.put(sim.R,sim.ACT)
        s.put(sim.R+4,k)
        assert s.call(fn)==1
        return s.get(sim.R)
    ids=[1119,3007,3008,FIRST-1,*range(FIRST,FIRST+7)]
    for k in ids:call(0x14444,k)
    for k in ids:assert call(0x1456c,k)==int(k<=MO)
    for k in reversed(ids):
        call(0x144d8,k)
        assert not call(0x1456c,k)
        if k>FIRST:assert call(0x1456c,k-1)
    print('ARM item flags passed for stock, extended, all six new and first invalid ID.')

def camp(read):
    rows0=list(arc(read(tower.STAGE+'a00.arc')))
    visual=np.concatenate(list(geom.visual(rows0,True)))
    common=list(arc(read(tower.COMMON)))
    def get(which):return next(b for n,t,b in common if n.endswith('m18a00d-'+which))
    def mesh(suffix):
        b=get('a-'+suffix)
        s=sbc.parse(b)
        assert sbc.write_gu(s)==b and sbc.build_aabbs(s)==s['aabb'] and sbc.grid_mem(s)==s['gridmem']
        v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
        return v[np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9]].astype(float)
    floor,wall=mesh('g00'),mesh('w00')
    assert len(floor)==852 and len(wall)==410
    assert np.array_equal(floor,mesh('g00-shell')) and np.array_equal(wall,mesh('w00-shell'))
    info=get('info')
    assert info[77]==1 and info[109]==255
    supply,end,spawn=[np.array(struct.unpack_from('<3f',info,o)) for o in (32,64,96)]
    radius,height=struct.unpack_from('<2f',info,80)
    assert np.linalg.norm((end-spawn)[[0,2]])>radius+500
    gaps=[]
    for target in (supply,end):
        distance=np.linalg.norm((target-spawn)[[0,2]])
        for s in np.linspace(0,1,41):
            x,y,z=spawn+(target-spawn)*s
            p=geom.vertical(floor,x,z)
            q=geom.vertical(visual,x,z)
            assert len(p) and len(q) and abs(p.max()-y)<90,(x,y,z,p)
            gaps.append(np.min(abs(q-p.max())))
            if s==1 and target is end:assert y<p.max()<y+height
        dx,dy,dz=target-spawn
        direction=round(np.arctan2(dz,dx)*360/np.pi)%720
        distances=geom.walls(wall-spawn,110)
        assert distances[direction]>distance-(radius if target is end else 100),(distance,distances[direction])
    print('Camp paths, 82 floor checks, maximum visual delta',round(float(max(gaps)),2))
    assert max(gaps)<40
    mist=animated=0
    for n,t,b in arc(read(tower.STAGE+'a01.arc')):
        if t!=tower.MRL:continue
        for i in range(u(b,8)):
            o=u(b,24)+60*i
            texture=u(b,u(b,o+52)+124)-1
            if 'GSM_HQ' in cstr(b,u(b,20)+76*texture+12):
                mist+=1
                if u(b,o+48):
                    p=u(b,o+56)
                    assert p%16==0 and u(b,p+8)==u(b,p+68)>0
                    animated+=1
    assert mist==20 and animated>=3
    print('Mist materials',mist,'with animated UVs',animated)

def gear(read,gu):
    b=read(SUB)[256:]
    order=b[0x1a9e1c:0x1a9e1c+59]
    assert sorted(order)==list(range(59))
    keys=[cstr(b,u(b,0x1b8f78+4*i)) for i in order]
    assert keys[-1]=='tundra'
    chunks=list(sections(read(TUNDRA)))
    output={name.split('\\')[-1]:(r[8],rec) for name,r,rec in rows(chunks[-2][1])}
    messages={name:(base,langs) for name,base,langs in labels(chunks[-1][1])}
    assert len(output)==63 and len(messages)==13
    stock=archives(gu)
    counts={k:u(stock[k],4) for k in output}
    lengths={k:u(stock[k+'_eng'],24) for k in messages}
    for key in keys:
        raw=read(NX+'mhgu_de/'+key+'.bin')
        for t,s in sections(raw):
            if t==b'TBLA':
                for n,r,rec in rows(s):
                    k=n.split('\\')[-1]
                    if k not in counts:continue
                    assert counts[k]==r[8],(key,n,counts[k],r[8])
                    assert len(rec)==r[9] and all(len(a)==r[7] for a in rec)
                    counts[k]+=len(rec)
            if t==b'TXTA':
                for i in range(u(s)):
                    k,start,n,o=struct.unpack_from('<4I',s,4+i*16)
                    k=cstr(s,k)
                    if k not in lengths:continue
                    assert lengths[k]==start,(key,k,lengths[k],start)
                    lengths[k]+=n
    for k,(base,langs) in messages.items():
        assert all(all(x for x in values) and base+len(values)==lengths[k] for values in langs)
    assert counts['itemData']==3264 and counts['armorSeriesData']==1400
    assert messages['itemData'][1][0][-2]=='Cloudy Moonshard'
    assert messages['armorSeriesData'][1][0][0]=='Lambent Casque'
    assert messages['armorSeriesData'][1][0][10]=='Silhouette Casque'
    for i,r in enumerate(output['itemData'][1]):assert u(r)==FIRST+i and r[6]==99
    for j,r in enumerate(output['armorSeriesData'][1]):
        assert u(r)==1398+j and r[15:17]==bytes((1-j,j))
        assert r[104]+r[105]==7
    def recipe(b,offset,expected,create):
        stride=3+int(create)
        for j,(item,n) in enumerate(expected):
            o=offset+j*stride
            assert h(b,o)==item and b[o+2]==n and item<counts['itemData']
            if create:assert b[o+3]==(2 if not j else 0)
    for i,rec in enumerate(SUITS):
        r=output[f'armorCreateA{i:02}'][1][0]
        assert struct.unpack_from('<4H',r)==(1398,1399,0,0)
        recipe(r,10,rec,True)
    assert [h(r,8) for r in output['armorProcessA00'][1]]==list(range(2,8))
    for i,(_,_,_,rec,up) in LINES.items():
        k=f'weapon{i:02}'
        first,bases=output[k+'BaseData']
        lv,levels=output[k+'LevelData']
        assert counts[k+'MsgData']==counts[k+'BaseData'] and lengths[k+'MsgData']==6*counts[k+'BaseData']
        create=output[f'weaponCreateW{i:02}'][1][0]
        assert h(create)==1 and h(create,2)==first
        recipe(create,6,rec,True)
        assert len(levels)==len(bases)==1+bool(up)
        for j,r in enumerate(bases):
            assert u(r)==first+j and r[9:11]==bytes([1,0])
            assert u(levels[j])==lv+j and levels[j][4:6]==bytes([first+j,1])
            assert u(output[k+'MsgData'][1][j])==first+j
            pr=output[f'weaponProcessW{i:02}'][1][j]
            assert h(pr)==first+j and h(pr,2)==1
            if j:recipe(pr,4,up,False)
            if j or not up:assert not any(r[-10:])
            else:assert r[-10:-8]==bytes([1,first+1])
    print('Verified append order in all 59 packages, 63 data blocks, 13 text blocks, 7 language slots, 10 armor pieces and 18 weapons.')

def drops(read,old):
    allowed={'hagi_s4_em037_00',*REWARDS}
    changed=set()
    for path in (EM,QUEST):
        a=list(arc(old(path)))
        b=list(arc(read(path)))
        assert len(a)==len(b)
        for (n,t,data),(k,v,orig) in zip(b,a):
            assert (n,t)==(k,v)
            if data==orig:continue
            name=n.split('/')[-1]
            changed.add(name)
            if name in REWARDS:
                group=REWARDS[name]
                assert data[:9]==orig[:9] and data[9]==len(group)
                assert [struct.unpack_from('<HBB',data,24+4*j) for j in range(data[9])]==group
                assert data[27+4*data[9]]==255
            else:
                assert data[:26]==orig[:26] and len(data)==len(orig)
                for start,group in zip([0,data[8],data[14]],CARVES):
                    pos=26+4*start
                    for it,q,p in group:
                        assert struct.unpack_from('<BBH',data,pos)==(p,q,it)
                        pos+=4
                    assert data[pos:pos+4]==b'\xff\xff\0\0'
    assert changed==allowed
    assert {it for it,q,p in REWARDS['rem_130370']}>=set(range(SH,MO+1))
    print('Carves, two quest pools and unchanged hunt, moveset and monster assets verified.')
