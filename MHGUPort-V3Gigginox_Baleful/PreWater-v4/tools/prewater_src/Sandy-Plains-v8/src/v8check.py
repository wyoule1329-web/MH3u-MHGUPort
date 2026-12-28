"""Inspect reloaded room data from both delivered game ZIPs."""
import json,struct,sys,zipfile
from pathlib import Path
import numpy as np
from collections import Counter,defaultdict
import mod,scene,sands,port,v8
from fields import DISPLAY
from tower import MOD,MRL
def scene_data(d):
    files={(n,t):b for n,t,b in port.arc(d)}
    return files
def parts(data):
    m=mod.parse(data)
    v=np.frombuffer(m['vb'],np.uint8).reshape(-1,24)
    pos=v[:,:12].copy().view('<f4');uv=v[:,16:20].copy().view('<f2')
    assert np.isfinite(pos).all() and np.isfinite(uv).all()
    keys=[v.tobytes().hex() for v in pos]
    result=[]
    for e in m['mesh_list']:
        ix=np.frombuffer(m['ib'],'<u2',e['numIndices']+1,e['indexStart']*2).reshape(-1,4)[:,:3]
        name=m['material_names'][e['material']]
        result.append((name,e['alpha'],[[keys[k] for k in tri] for tri in ix],ix))
    return result,pos,uv,v
def faces(parts,condition):
    return Counter(min((a,b,c),(b,c,a),(c,a,b)) for nm,al,ts,ix in parts if condition(nm) for a,b,c in ts)
def borders(parts):
    solid=set();blend=set()
    for name,al,ts,ix in parts:
        side=blend if al else solid
        for x,y,z in ts:
            for a,b in ((x,y),(y,z),(z,x)):side.add(tuple(sorted((a,b))))
    return solid,blend
def audit(v7,folder):
    edges=json.loads((folder/'boundaries.json').read_text())
    assert port.digest(v7)==v8.V7
    with zipfile.ZipFile(v7) as orig,zipfile.ZipFile(folder/v8.UPDATE) as z:
        assert orig.namelist()==z.namelist() and z.testzip() is None
        changes=[n for n in orig.namelist() if orig.read(n)!=z.read(n)]
        assert set(changes)=={v8.path(a) for a in range(12)}
        print('Only the 12 daytime room files differ. All other 255 files match V7 exactly.')
        total=0
        for a in range(12):
            key=f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
            old=scene_data(orig.read(v8.path(a)));now=scene_data(z.read(v8.path(a)))
            assert old.keys()==now.keys()
            assert {k for k in now if old[k]!=now[k]}=={(key,t) for t in ((MOD,MRL) if a in (5,8,10) else (MOD,))}
            prior,*_=parts(old[key,MOD]);ps,p,uv,v=parts(now[key,MOD])
            solid,blend=borders(ps)
            expected={tuple(sorted((x,y))) for _,__,x,y in edges[str(a)] if x!=y}
            both=expected&solid&blend
            print('Area',DISPLAY[a],'edge pairs',len(expected),'shared in final model',len(both),'missing solid',len(expected-solid),'missing blend',len(expected-blend))
            assert both==expected
            total+=len(both)
            if a not in (5,8,10):
                before=mod.parse(old[key,MOD]);after=mod.parse(now[key,MOD])
                assert before['ib']==after['ib'] and before['material_names']==after['material_names']
                vb=np.frombuffer(before['vb'],'u1').reshape(-1,24)
                assert np.array_equal(v[:,12:],vb[:,12:])
                assert np.linalg.norm(vb[:,:12].copy().view('<f4')-p,axis=1).max()<2.1
            if a==5:
                solid_patch=next((name,al,ts) for name,al,ts,ix in ps if name=='XfBAW_0__m00_12')
                assert solid_patch[1]==0 and len(solid_patch[2])==220
                wall=next(r for r in scene.cafe_meshes(5,True) if r[1]==solid_patch[0])
                assert np.array_equal(p[next(ix for name,al,ts,ix in ps if name==solid_patch[0])],wall[4][wall[-1].reshape(-1,3)])
                print('Area 5 all 220 patch faces match the source floor exactly.')
            if a==10:
                k='XfB_W__m00_30'
                r=next(r for r in scene.cafe_meshes(10,True) if r[1]==k)
                src={tuple(sorted(v.tobytes().hex() for v in tri)) for tri in r[4][r[-1].reshape(-1,3)]}
                matches=lambda ms:src.intersection(tuple(sorted(tri)) for n,al,tris,ix in ms if n==k for tri in tris)
                print('Area 11 bone ground',len(matches(prior)),'to',len(matches(ps)),'of',len(src))
                assert len(matches(ps))==len(src)==195 and len(matches(ps)-matches(prior))==136
            if a==8:
                base=faces(prior,lambda n:n in sands.TILES)
                new=faces(ps,lambda n:'SPSand' in n)
                assert base==new
                for name,al,ts,ix in ps:
                    if not ('SPSand' in name or 'SPFade' in name):continue
                    k=int(name[-1])
                    wanted=sands.uv_for(p,k).astype('<f2');wanted[:,1]=(1-sands.uv_for(p,k)[:,1]).astype('<f2')
                    assert np.array_equal(uv[ix],wanted[ix])
                    assert bool(al)==('SPFade' in name)
                    if al:
                        for x,y,z0 in ts:assert min((x,y,z0),(y,z0,x),(z0,x,y)) in new
                print('Area 10',sum(base.values()),'unchanged solid faces. UV continuity and matching fades checked.')
        assert total==2297
        print('Shared full-opacity edges in final data',total)
if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
