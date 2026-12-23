"""Sandy Plains terrain layer conversion. Inputs are the Wii U meshes and V7 daylight rooms."""
from collections import defaultdict
import struct
import numpy as np
from scipy.spatial import cKDTree
import scene, hills, surface
from fields import stage,DISPLAY,floor,pack
from port import arc
from tower import MOD,TEX,MRL,model,library,source,namehash

def states(a):
    main=next(b for n,t,b in stage(a) if t==MRL and n.endswith(f'/m02a{a:02}d'))
    _,_,nm,_,_,_,mo=struct.unpack_from('>4s6I',main)
    ret={}
    for i in range(nm):
        w=struct.unpack_from('>15I',main,mo+i*60)
        ret[w[1]]=(w[3],(w[7]>>12)&15)
    return ret

def joins(a,rows,orig):
    # A blend patch can share a full-opacity edge with the opaque ground.
    # The old offset on only one side of such an edge created a real crack.
    # Track each 3-D edge, including UV splits, before expanding the models.
    solids={}; anchors={}; snap=defaultdict(set); boundaries=[]
    for i,r in enumerate(rows):
        if r[3] or '_SP' in r[1]:continue
        p=orig[i][4];keys=[x.tobytes() for x in p]
        for j,k,l in r[-1].reshape(-1,3).tolist():
            for u,v in ((j,k),(k,l),(l,j)):
                solids[tuple(sorted((keys[u],keys[v])))]=i
    for i,r in enumerate(rows):
        if not r[3] or '_SP' in r[1]:continue
        p=orig[i][4];c=r[7];keys=[x.tobytes() for x in p]
        if (r[4]==p).all():continue
        es={}
        for j,k,l in r[-1].reshape(-1,3).tolist():
            for u,v in ((j,k),(k,l),(l,j)):
                if min(c[u,3],c[v,3])<250:continue
                key=tuple(sorted((keys[u],keys[v])))
                if key in solids:es[key]=None if key in es else (u,v)
        for edge,ev in es.items():
            if ev is None:continue
            u,v=ev
            mid=(p[u]+p[v])*.5
            if np.linalg.norm(mid[::2])>9900 or abs(mid[1])>2500:continue
            try:h=floor(a,mid)
            except ValueError:continue
            if abs(mid[1]-h)>130:continue
            for k in ev:anchors[keys[k]]=p[k]
            boundaries.append((i,solids[edge],u,v))
    for i,r in enumerate(rows):
        if not r[3] or '_SP' in r[1]:continue
        for j,x in enumerate(orig[i][4]):
            if x.tobytes() in anchors:snap[i].add(j)
    return anchors,snap,boundaries

def pins(a,rows,orig):
    anchors,points,edges=joins(a,rows,orig)
    if not edges:return [],[]
    allpos=np.unique(np.vstack([r[4][np.unique(r[-1])] for r in rows if not r[3] and '_SP' not in r[1]]),axis=0)
    tree=cKDTree(allpos)
    verts=[];traces=[]
    for i,ids in points.items():
        ix=sorted(ids);p=orig[i][4][ix]
        d,j=tree.query(p)
        assert d.max()<.41
        rows[i][4][ix]=allpos[j]
        verts.extend(allpos[j])
    for i,k,u,v in edges:
        traces.append((rows[i][1],rows[k][1],rows[i][4][u].copy(),rows[i][4][v].copy()))
    print('Area',DISPLAY[a],'joined edges',len(edges),'anchored positions',len(anchors))
    return verts,traces

def layers(a):
    raw=[r for r in scene.cafe_meshes(a,True) if not scene.horizon.distant(a,r[4])]
    rows=list(scene.cafe_meshes(a))
    assert len(raw)==len(rows) and all(x[1:4]==y[1:4] for x,y in zip(raw,rows))
    state=states(a)
    if a==5:
        # This uninterrupted part of the floor uses a name beginning XfBA,
        # yet the 3U render state is solid and its texture and vertices are
        # fully opaque. Treating it as a raised decal exposed the sky.
        r=rows[38]
        assert r[1]=='XfBAW_0__m00_12' and state[namehash(r[1])]==(0x62b2d095,0)
        assert r[7][:,3].min()==255 and len(r[-1])==660
        rows[38]=(*r[:3],False,raw[38][4].copy(),*r[5:])
    # The original surface welder operates on the solid scenery only.
    # Anchor decal boundaries to its output before serializing either half.
    surface.weld([r for r in rows if not r[3] and '_SP' not in r[1]])
    _,traces=pins(a,rows,raw)
    if a==6:rows=[r for r in rows if not hills.group(r[1])]
    rows.append(scene.dome(a==1))
    rows.sort(key=lambda r:(r[3],-np.linalg.norm(r[4],axis=1).mean()))
    if a==10:
        # The bones and sand occupy the same surface. On Cafe priority 10
        # covers priority 0. Select that material before dropping duplicates.
        top=next(r for r in rows if r[1]=='XfB_W__m00_30')
        assert state[namehash(top[1])]==(0x62b2d095,10)
        rows=[top]+[r for r in rows if r is not top]
    rows=surface.repair(a,rows)
    if a==8:
        import sands
        rows=sands.retile(rows)
        rows.insert(0,surface.sand_backing(rows))
    return rows,traces

def room(a,d,old):
    before=list(arc(d));key=f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
    donor=next(b for n,t,b in before if n==key and t==MOD)
    rows,traces=layers(a)
    mdl,mats=model(rows,donor)
    assert len(set(x[0] for x in mats))==len(mats)
    assert set(m[1] for m in mats)<=set(n for n,t,b in before if t==TEX)
    lib=library(source(arc(old('arc/stage/m34d/a01.arc')),MRL),mats,{})
    out=[]
    for n,t,b in before:
        if n==key and t==MOD:b=mdl
        if n==key and t==MRL:b=lib
        out.append((n,t,b))
    return pack(out),traces
