"""Coastal Volcano terrain conversion using the V8 edge checks."""
from collections import defaultdict
import struct
import numpy as np
from scipy.spatial import cKDTree
import scene, surface
from fields import stage,DISPLAY,floor,pack
from port import arc
from tower import MOD,TEX,MRL,model,library,source,namehash

def states(a):
    main=next(b for n,t,b in stage(a) if t==MRL and n.endswith(f'/m05a{a:02}d'))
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
    raw=list(scene.cafe_meshes(a,True))
    rows=list(scene.cafe_meshes(a))
    assert len(raw)==len(rows) and all(x[1:4]==y[1:4] for x,y in zip(raw,rows))
    info=states(a);seen=set()
    # Preserve solid faces even where a material name starts with XfBA.
    for i,r in enumerate(rows):
        if '_SP' in r[1] or not r[3]:continue
        st,bias=info.get(namehash(r[1]),(None,0))
        if st!=0x62b2d095 or r[7][:,3].min()!=255:continue
        if r[2] not in seen:
            tex=next(b for n,t,b in stage(a) if n==r[2] and t==TEX)
            if tex[13]==11:seen.add(r[2])
        if r[2] in seen:
            rows[i]=(*r[:3],False,raw[i][4].copy(),*r[5:])
    surface.weld([r for r in rows if not r[3] and '_SP' not in r[1]])
    _,traces=pins(a,rows,raw)
    rows.append(scene.dome(False))
    def order(r):
        bias=info.get(namehash(r[1]),(0,0))[1]
        return (r[3],0 if r[3] else -bias,-np.linalg.norm(r[4],axis=1).mean())
    rows.sort(key=order)
    return surface.repair(a,rows),traces
