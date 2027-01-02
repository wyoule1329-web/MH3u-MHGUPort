"""Independent comparisons on the shipped files plus a byte-identical rebuild."""
from build16 import *
from terrain16 import SNOW,KEY,AIR,SDL,AIRMATS
from collections import Counter
import sdl
def take(rows,t):
    d,=[d for n,k,d in rows if k==t]
    return d
def tracks(a):
    data=take(a,SDL)
    s=sdl.parse(data)
    assert sdl.build(s)==data
    return {(j,n.lower(),k):(tuple(v['times']),v['values'])for j,n,_,t in sdl.objects(s)for k,v in t.items()}
def scenecheck(i,a,b):
    x,y=tracks(a),tracks(b)
    assert x.keys()==y.keys()
    changes=set()
    for key,old in x.items():
        if old!=y[key]:
            assert old[0]==y[key][0]
            changes.add(key[1:])
            if key[1]=='s2-infinitelight':
                oldval=np.frombuffer(old[1],'<f4').reshape(-1,4)
                newval=np.frombuffer(y[key][1],'<f4').reshape(-1,4)
                assert np.allclose(oldval[:,:3]*KEY[i],newval[:,:3])
                assert np.array_equal(oldval[:,3],newval[:,3])
    expected=set()
    if i in KEY:expected={('s2-infinitelight','mColor')}
    if i==5:expected={('bloomfilter','mBloomColor'),('bloomfilter','mThrethold')}
    assert changes==expected
def footprint(p):
    return Counter(tuple(sorted(map(tuple,tri[:,::2])))for tri in p)
def floorcheck(old,new,raw,offset):
    base=old[69];after=new[69]
    survey=old[65]
    verts=survey['pos'][survey['tri']]
    n=np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0])
    # Independently find flat floor triangles with no opaque support under
    # their centroids. Ignore the painted walls and the remote background.
    flat=(n[:,1]>0)&(abs(verts[:,:,1]-8).max(1)<1)
    sample=verts[flat].mean(1)
    def covered(ms,pts):
        tri=np.vstack([h['pos'][h['tri']]for h in ms if h['mat'][7]>>24==140 and h['visible']])
        a,b,c=tri.transpose(1,0,2)
        b=b-a;c=c-a
        det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
        hits=[]
        with np.errstate(invalid='ignore',divide='ignore'):
            for x,y,z in pts:
                u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/det
                v=(b[:,0]*(z-a[:,2])-b[:,2]*(x-a[:,0]))/det
                h=a[:,1]+b[:,1]*u+c[:,1]*v
                hits.append(np.any((det<-1)&(u>=0)&(v>=0)&(u+v<=1)&(abs(h-y)<5)))
        return np.array(hits)
    uncovered=~covered(old,sample)
    holes=verts[flat][uncovered]
    added=after['ids'][len(base['ids']):].reshape(-1,4)
    assert np.all(added[:,0]==65535)
    tri=after['pos'][added[:,1:]]
    assert len(tri)==len(holes)==38 and footprint(tri)==footprint(holes)
    assert np.all(tri[:,:,1]==8)and np.all(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]>0)
    assert after['tex']=='jimenA' and after['mat'][7]>>24==140 and np.all(after['v'][added[:,1:],23]==255)
    assert len(after['v'])==len(base['v'])+22
    assert len(set(added[:,1:].ravel())&set(range(len(base['v']))))==16
    assert np.all(covered(new,sample))
    # Cover seven interior positions on each new face. The top layer
    # retains positive clearance from every added floor point.
    weights=np.array([[1,1,1],[8,1,1],[1,8,1],[1,1,8],[4,4,1],[4,1,4],[1,4,4]],float)
    weights/=weights.sum(axis=1)[:,None]
    grid=(weights@holes).reshape(-1,3)
    assert covered(new,grid).all()
    assert new[65]['pos'][survey['tri'][flat][uncovered],1].min()>8.18
    env=np.frombuffer(raw,'<f4',36,offset+144*69)
    assert (tri>=env[8:11]).all() and (tri<=env[12:15]).all()
    print('  Area 5   Ice glare reduced locally and bloom lowered. All 38 previously unsupported faces now have solid backing.')
    print('           16 shared floor vertices, 22 new vertices, 266 interior samples covered.')
def check(i,a,b):
    def parsed(rs):return readmodel(take(rs,MOD),take(rs,MRL))
    old=parsed(a);new=parsed(b)
    assert old['material_names']==new['material_names']
    assert max(new['indices'],new['vertices'])<65535
    assert new['edges']==sum(len(h['tri'])for h in new['mesh_list'])
    assert new['edges']==old['edges']+(38 if i==5 else 0)
    disabled=[];total=0;before=[];after=[]
    for j,(h,k) in enumerate(zip(old['mesh_list'],new['mesh_list'],strict=True)):
        assert np.isfinite(k['pos']).all() and np.isfinite(k['uv']).all()
        assert (k['mat'],k['tex'],k['material'])==(h['mat'],h['tex'],h['material'])
        assert np.array_equal(h['ids'],k['ids'][:len(h['ids'])])
        if (i,j)!=(5,69):assert len(h['ids'])==len(k['ids'])and len(h['v'])==len(k['v'])
        if (i,j)!=(5,65):assert np.array_equal(h['v'][:,:20],k['v'][:len(h['v']),:20])
        else:
            assert np.array_equal(h['pos'][:,::2],k['pos'][:,::2])
            assert abs(h['pos'][:,1]-k['pos'][:,1]).max()<.20
            assert np.array_equal(h['v'][:,12:],k['v'][:,12:])
        mat=old['material_names'][h['material']]
        if mat in AIRMATS:
            assert h['visible'] and not k['visible'] and np.all(k['v'][:,23]==0)
            assert np.array_equal(h['v'][:,:23],k['v'][:,:23])
            disabled.append(j);continue
        assert h['visible']==k['visible']
        if i in SNOW and h['tex']in SNOW[i][1]:
            assert np.array_equal(h['v'][:,23],k['v'][:,23])
            x=h['v'][:,20:23];y=k['v'][:,20:23]
            assert np.all(x<=y) and np.all(y<=np.maximum(x,117))
            changed=(x!=y).any(1)
            total+=int(changed.sum())
            before.extend(x[changed].max(1));after.extend(y[changed].max(1))
        elif i==5 and j in (2,45,47,79):
            assert np.all(k['v'][:,20:]<=h['v'][:,20:])
        elif (i,j)==(5,65):assert (h['pos'][:,1]!=k['pos'][:,1]).sum()==3
        else:assert np.array_equal(h['v'],k['v'][:len(h['v'])]),(i,j)
    assert tuple(disabled)==AIR.get(i,())
    assert (total>0)==(i in SNOW)
    note='unchanged'
    if total:note='%d vertices, median peak %d to %d'%(total,np.median(before),np.median(after))
    print('PASS  %-6s Snow recovery  %-43s  Disabled air meshes %d'%('Camp' if not i else 'Area '+str(i),note,len(disabled)))
    if i==5:floorcheck(old['mesh_list'],new['mesh_list'],take(b,MOD),new['envelopes_off'])
    scenecheck(i,a,b)
    return len(disabled)
def verify(src,dest):
    if not __debug__:raise ValueError('Enable assertions')
    print('Tundra v16   |   Static checks on the distribution ZIP\n')
    original(src,-1)
    with ZipFile(dest)as z:
        assert z.testzip()is None and z.namelist()==[BASE%i for i in range(10)]
    count=untouched=0
    for i in range(10):
        old=original(src,i);new=load(dest,BASE%i)
        assert new==edit(i,old)
        a,b=rows(old),rows(new)
        changed=[]
        for j,(x,y) in enumerate(zip(a,b,strict=True)):
            assert x[:2]==y[:2]
            if x[2]!=y[2]:changed.append(x[1])
            else:
                def member(d):
                    size,_,offset=u('<3I',d,80+80*j)
                    return d[offset:offset+size]
                assert member(old)==member(new)
                untouched+=1
        assert sorted(changed)==sorted([MOD]+([SDL]if i in KEY or i==5 else[]))
        count+=check(i,a,b)
    assert count==7
    print('\nPASS  Ten room archives rebuild exactly. %d unchanged compressed members.'%untouched)
    print('PASS  All v15 index strips retained. Only Area 5 adds triangles.')
    print('PASS  Seven cave drift and mist draws disabled in Areas 4 to 7.')
    print('PASS  Texture files, audio, outdoor snowfall and both Area 7 ice reflection draws retained.')
    print('PASS  No shared map replacement. The v15 climb, drops, collision and exits stay installed.')
    print('No Suyu session. Screen brightness and final rendering still require an in-game check.')
    print('\nSHA-256  '+sha(Path(dest).read_bytes()))
if __name__=='__main__':verify(*sys.argv[1:])
