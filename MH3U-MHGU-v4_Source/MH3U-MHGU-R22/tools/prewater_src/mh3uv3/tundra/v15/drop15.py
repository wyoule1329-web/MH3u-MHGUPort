"""Use GU directional ledges at the edge of the original higher G00 sheet."""
import numpy as np
from struct import pack,iter_unpack
import sbc
from build13 import geometry
from build14 import rows

SPANS=((867,877,882), (911,), (909,), (949,941,942,940,888))
DROPS={x for seq in SPANS for x in seq}
def outward(a,b):
    d=b-a
    return np.array([-d[2],0,d[0]])/np.hypot(d[0],d[2])
def rim(data):
    g=geometry(data)
    gi=np.frombuffer(sbc.parse(data)['tris'],'<u2').reshape(-1,16)[:,9]
    es={}
    for j,v in enumerate(g):
        if gi[j] not in (1,3,5,6):continue
        for a,b in zip(v,v[[1,2,0]]):
            key=tuple(sorted([tuple(a),tuple(b)]))
            es[key]=None if key in es else (j,a.copy(),b.copy())
    path={tuple(x[1]):x for x in es.values()if x is not None and gi[x[0]]==5 and x[0]!=896}
    q=next(a for a in path if a not in [tuple(b)for j,a,b in path.values()])
    seq={}
    while q in path:
        j,a,b=path.pop(q)
        q=tuple(b)
        # Meet the two ends of the working climb strip, including the
        # seven-unit step between the rendered shelf and its contact wall.
        if j==874:b[1]=500.
        seq[j]=(a,b)
        if j==894:break
    assert len(seq)==29 and set(seq)>=DROPS and 876 in seq
    # Continue the last short section 65 units along the nearly straight
    # rim. Keep the solid stop ahead of the rock pinch near the area exit.
    a,b=seq[888];c,d=seq[938]
    assert np.array_equal(b,c)
    middle=c+.20*(d-c)
    assert np.linalg.norm(np.cross(middle-a,b-a))/np.linalg.norm(middle-a)<5
    seq[888]=(a,middle);seq[938]=(middle,d)
    return seq
def descend(data,ground):
    s=sbc.parse(data)
    assert sbc.write_gu(s)==data and len(s['parts'])==1
    assert (s['nB'],s['nG'])==(1144,12)
    groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    drop=groups[11].copy()
    assert tuple(drop[:3])==(0x20004f1,0,0x10001)
    drop[2]=0x30000  # 200-unit, inward-facing down ledge, as on m28 area 3
    groups=np.vstack((groups,drop))
    vertices=np.frombuffer(s['verts'],'<f4').reshape(-1,4).tolist()
    seen={tuple(v[:3]):j for j,v in enumerate(vertices)}
    def index(v):
        if tuple(v)not in seen:
            seen[tuple(v)]=len(vertices)
            vertices.append([*v,0])
        return seen[tuple(v)]
    old=list(iter_unpack('<3f4HI4sI',s['tris']))
    # Inset ledge stops are solid. Keep the far end caps, the original
    # climb and all cliff faces, then rebuild the rim at the floor itself.
    remove={i for i,r in enumerate(old)if r[6]==0}-{348,349,354,355}
    assert len(remove)==24
    faces=[];tris=[];new={65535:65535}
    for j,row in enumerate(old):
        if j not in remove:
            new[j]=len(tris)
            tris.append(row)
    for a,b,order,g in iter_unpack('<HH4sH',s['polys']):
        if a in remove:
            assert b==65535 or b in remove
            continue
        faces.append((new[a],new[b],order,g))
    def tri(a,b,c,g,flags,direction):
        n=np.cross(b-a,c-a)
        n/=np.linalg.norm(n)
        assert n@direction<-.999
        faces.append((len(tris),65535,b'\xff'*4,g))
        tris.append((*n,index(a),index(b),index(c),g,0,bytes(flags),0))
    seq=rim(ground)
    up=np.array([0.,200.,0.])
    ids=list(seq)
    for k,(j,(a,b)) in enumerate(seq.items()):
        if j==876:continue
        g=12 if j in DROPS else 0
        # Shared diagonal and side adjacency. Open ends have a boundary flag.
        right=k==0 or ids[k-1]==876 or (ids[k-1]in DROPS)!=(j in DROPS)
        left=k+1==len(seq) or ids[k+1]==876 or (ids[k+1]in DROPS)!=(j in DROPS)
        v=outward(a,b)
        if right and left:
            tri(b+up,b,a,g,(4,0,1,0),v)
            tri(b+up,a,a+up,g,(1,4,0,0),v)
        elif right:
            tri(b+up,b,a,g,(4,0,1,0),v)
            tri(b+up,a,a+up,g,(1,0,0,0),v)
        else:
            tri(a+up,b+up,b,g,(0,4,1,0)if left else(0,2,2,0),v)
            tri(a+up,b,a,g,(1,0,2,0)if left else(2,0,2,0),v)
    s.update(nA=len(faces),nB=len(tris),nC=len(vertices),nG=len(groups),
             verts=np.asarray(vertices,'<f4').tobytes(),groups=groups.tobytes(),
             tris=b''.join(pack('<3f4HI4sI',*r)for r in tris),
             polys=b''.join(pack('<HH4sH',*r)for r in faces))
    s['parts'][0]['pairs']=(0,s['nA'],0,s['nB'],0,s['nC'])
    bounds=np.frombuffer(s['bbox'],'<f4').reshape(2,4)
    assert (np.asarray(vertices)>=bounds[0]).all() and (np.asarray(vertices)<=bounds[1]).all()
    s['aabb']=sbc.build_aabbs(s)
    grid=s['grids'][0]
    s['grids']=[sbc.build_grid(s,0,grid['nx'],grid['nz'])]
    out=sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(out))==out
    return out
def item(r,k):
    j,=[j for j,(n,t,d)in enumerate(r)if n.endswith('a07d-a-'+k+'00')]
    return j,r[j][2]
def mapedit(r):
    j,w=item(r,'w')
    return {j:descend(w,item(r,'g')[1])}
