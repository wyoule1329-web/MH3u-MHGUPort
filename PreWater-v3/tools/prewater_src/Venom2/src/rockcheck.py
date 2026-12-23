"""Offline checks of packaged V7 breakables, their floor and all navigation edges."""
from seventh import *
from tower import MOD,MRL,TEX,namehash
import gusdl as gs, mod, waypoint, lanes
from shorecheck import distance

def models(prior,read):
    def room(get):
        return next(mod.parse(d) for n,t,d in arc(get(ROOM)) if t==MOD and n.endswith('/m05a04d'))
    def meshes(o,origin):
        allv=np.frombuffer(o['vb'],'u1').reshape(-1,24)
        seen={}
        for r in o['mesh_list']:
            key=o['material_names'][r['material']]
            start=r['minV']
            v=allv[start:r['maxV']+1]
            p=v[:,:12].copy().view('<f4')+origin
            idx=np.frombuffer(o['ib'],'<u2',r['numIndices']+1,r['indexStart']*2).reshape(-1,4)
            assert (idx[:,3]==65535).all()
            ix=idx[:,:3].astype(int)-start
            assert 0<=ix.min() and ix.max()<len(p)
            seen[key]=seen.get(key,0)+1
            key=key+"#"+str(seen[key])
            yield key,(p,v[:,12:],ix)
    orig=dict(meshes(room(prior),(0,0,0)))
    cooked=dict(meshes(room(read),(0,0,0)))
    assert len(orig)==77 and len(cooked)==71 and not any(map(outcrops.group,cooked))
    sh={(n,t):d for n,t,d in arc(read(SHARED))}
    assert len([n for n,t in sh if t==gs.T_SDL])==2
    assert not any(n.startswith('stage/m18d/') for n,t in sh)
    hits={}
    for k,origin in outcrops.BASE.items():
        key=outcrops.key(k)
        sd=sh[f'stage/m05d/m05a04d/sdl/m05a04d-k{k:02}',gs.T_SDL]
        seq=gs.parse(sd)
        assert gs.build(seq)==sd
        tr={e['name']:gs.values(seq,e) for e in seq['ents'] if e['times'] is not None}
        assert tr['mId']==[k] and tr['mType']==[0] and tr['mLevel']==[1]
        assert tr['mBasePos'][0][:3]==origin and tr['mAtType']==[1]
        assert tr['mpModel'][0].replace(chr(92),'/')==key
        assert tr['PartsDisp']==[1,1,0] and tr['mOffset'][-1][1]<-900
        assert tr['mBaseRotY']==[0] and set(tr['mKowareSeReqArea'])=={4}
        p,q=[np.array(tr[f'mAtPos{j}'][0][:3])+origin for j in (0,1)]
        hits[k]=p,q,tr['mAtRadius'][0]
        o=mod.parse(sh[key,MOD])
        assert o['meshes']==3 and all(outcrops.group(name)==k for name in o['material_names'])
        lib=sh[key,MRL]
        magic,ver,nm,nt,_,to,mo=struct.unpack_from('<4s6I',lib)
        assert nm==len(o['material_names'])
        for j,s in enumerate(o['material_names']):
            w=struct.unpack_from('<15I',lib,mo+60*j)
            assert w[1]==namehash(s)
            i=struct.unpack_from('<I',lib,w[13]+(88 if w[2]==608 else 124))[0]-1
            assert 0<=i<nt
            name=lib[to+76*i+12:to+76*i+76].split(b'\0')[0].decode().replace(chr(92),'/')
            assert tex.decode(sh[name,TEX]).shape[-1]==4
        converted=dict(meshes(o,origin))
        assert cooked.keys().isdisjoint(converted)
        cooked.update(converted)
    assert cooked.keys()==orig.keys()
    for name,(p,v,ix) in orig.items():
        a,b,c=cooked[name]
        assert np.allclose(p,a,rtol=0,atol=.001) and np.array_equal(v,b) and np.array_equal(ix,c),name
    print('71 static and six movable meshes match V6 positions, indices, UVs, normals and colors. Both break schedules and textures resolve.')
    return hits

def collision(rows,hits):
    kod,=[b for n,t,b in rows if t==outcrops.KOD]
    assert struct.unpack_from('<I',kod,4)[0]==2
    assert list(struct.iter_unpack('<4BH',kod[8:]))==[(4,i,i-1,0,100) for i in (1,2)]
    t,ix,g=geom(4,True)
    owner=g[ix,3]>>8
    floor,fi,fg=geom(4)
    assert not (fg[fi,3]>>8).any()
    floor=floor[(fg[fi,2]&0x8000)==0]
    tested=0
    for n,typ,d in rows:
        if typ!=sbc.T_SBC or 'a04d-a-w00' not in n:continue
        s=sbc.parse(d)
        assert s['gridmem']==sbc.grid_mem(s) and sbc.write_gu(s)==d
        assert sbc.build_aabbs(s)==s['aabb']
        tri=np.frombuffer(s['tris'],'<u2').reshape(-1,16)
        v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
        groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
        parts={}
        for j,p in enumerate(s['parts']):
            grid=s['grids'][j]
            assert grid['raw']==sbc.build_grid(s,j,grid['nx'],grid['nz'])['raw']
            bit={0:0,1:1,3:2}[p['id']]
            _,_,start,num,off,nv=p['pairs']
            a=tri[start:start+num]
            ids=a[:,6:9].astype(int)
            assert ids.max()<nv
            pts=parts[bit]=v[off+ids]
            assert np.array_equal(pts,t[owner==bit])
            if not bit:continue
            assert set(groups[a[:,9],1]>>16&255)=={bit}
            if n.endswith('-shell'):continue
            contact=pts[groups[a[:,9],0]==0x02000001].reshape(-1,3)
            assert len(contact)>0
            x,y,r=hits[bit]
            v0=y-x
            f=np.clip((contact-x)@v0/(v0@v0),0,1)
            far=np.linalg.norm(contact-x-f[:,None]*v0,axis=1).max()
            assert far<=r
            print('Formation',bit,'wall triangles',len(pts),'outer hit extent',round(far,2),'within radius',r)
        assert set(parts)=={0,1,2}
        for broken in range(4):
            active=np.vstack([pts for bit,pts in parts.items() if not (bit&broken)])
            assert len(active)==np.count_nonzero((owner&broken)==0)
            for k,(x,y,z) in outcrops.BASE.items():
                # Walk across both axes of each footprint at 25-unit intervals.
                radius=400 if k==1 else 850
                probes=[]
                for dx,dz in ((1,0),(0,1)):
                    last=None
                    for u in range(-radius,radius+1,25):
                        a,b=x+dx*u,z+dz*u
                        yy,=vertical(floor,a,b)
                        if last is not None:assert abs(yy-last)<25
                        last=yy
                        probes.append(distance(active,np.array([a,yy,b]),yy+80))
                if k&broken:assert min(probes)>170,(n,k,broken,min(probes))
                else:assert min(probes)<15
            tested+=1
    assert tested==8
    print('All four break combinations on both wall and shell. Continuous ground under both formations and no remaining wall across either cleared footprint.')

def inspect_routes(rows,read):
    data={n:d for n,t,d in rows}
    w=waypoint.parse(data[WAY])
    ns=w['nodes']
    points=[np.array(n['pos']) for n in ns]
    seen={0}
    legs=[]
    for j,node in enumerate(ns):
        for z,*_ in node['links']:
            assert any(k==j for k,*_ in ns[z]['links'])
            if z>j:legs.append((points[j],points[z]))
    for _ in ns:
        for i in list(seen):seen.update(j for j,*_ in ns[i]['links'])
    assert len(seen)==len(ns)
    num=len(legs)
    for m in patrol5.PLAN:
        patrol=data[volcanic.routepath(m,'area_patrol')]
        obj,=[o for o in volcanic.stage5(patrol) if o['mAreaNo']==4]
        pts=[np.array(struct.unpack('<3f',e['mPointPos'].to_bytes(12,'little'))) for e in volcanic.arr(obj,'mAreaDataArray')]
        for p,q in zip(pts,pts[1:]+pts[:1]):
            assert any(lanes.dist(p,x)<35 and any(lanes.dist(q,points[i])<35 for i,*_ in ns[j]['links']) for j,x in enumerate(points))
            legs.append((p,q))
    patrol_count=len(legs)-num
    pp=lanes.records(data['stage/_point_pos/map05/m05a04'])
    for dest in {r[8] for r in pp if r[3]==10}:
        p,q=[np.array(next(r[:3] for r in pp if r[3]==10 and r[8]==dest and r[5]==var)) for var in (0,2)]
        legs.append((p,q))
    assert len(legs)==num+patrol_count+4
    assert all(patrol5.safe(p,q) for p,q in legs)
    names=[]
    for q,m in volcanic.QIDS.items():
        if 4 not in volcanic.links(m):continue
        names.append(volcanic.H[m][1])
        assert volcanic.routepath(m,'area_patrol') in PATROLS
        if volcanic.H[m][2]==4:
            pos=np.array(struct.unpack_from('<3f',next(arc(read(NX+f'loc/arc/quest/q{q:07}.arc')))[2],20))
            assert patrol5.space(pos,pos)>=patrol5.MARGIN and any(lanes.dist(pos,p)<35 for p in points)
    assert len(names)==7
    print('Area 5 hunts',', '.join(names))
    print(len(ns),'connected waypoints,',num,'links,',patrol_count,'patrol legs and 4 exits. Minimum clearance',round(min(patrol5.space(p,q) for p,q in legs),2))

def run(path,old):
    with zipfile.ZipFile(path) as z,zipfile.ZipFile(old) as last:
        read=lambda key:z.read(ROOT+key)
        hits=models(lambda key:last.read(ROOT+key),read)
        rows=list(arc(read(COM)))
        collision(rows,hits)
        inspect_routes(rows,read)
if __name__=='__main__':run(*sys.argv[1:])
