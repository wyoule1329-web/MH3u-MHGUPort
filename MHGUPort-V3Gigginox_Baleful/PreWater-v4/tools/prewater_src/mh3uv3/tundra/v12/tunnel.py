"""Clip a small portal in the existing Area 5 non-projectile collision.
Only the cylinder approach selected by the original area links is open.
"""
from struct import pack,unpack_from,iter_unpack
import numpy as np
import sbc

def clip(poly,v,h):
    # Inward plane v.p <= h. The two pieces share the cut edge.
    keep=[];outside=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da=float(v@a-h)
        db=float(v@b-h)
        (keep if da<=0 else outside).append(a)
        if (da<=0)!=(db<=0):
            p=a+(b-a)*(da/(da-db))
            keep.append(p)
            outside.append(p)
    return keep,outside

def stencil(start,end):
    start=np.array(start,dtype=float)
    start[1]=0
    axis=np.array(end,dtype=float)-start
    axis[1]=0
    axis/=np.linalg.norm(axis)
    o=np.array([-axis[2],0.,axis[0]])
    vertical=np.array([0.,1.,0.])
    # Preserve both sides, the overhead barrier and the far end past
    # the transfer. No alteration to the landing area or the floor.
    return [(v,dist+v@start) for v,dist in ((axis,821.),(-axis,-28.),(o,172.),(-o,172.),(vertical,300.),(-vertical,130.))]

def cropped(t,planes):
    poly=list(t)
    fringe=[]
    for v,h in planes:
        poly,discard=clip(poly,v,h)
        if len(poly)<3:return None
        if len(discard)>=3:fringe.append(discard)
    return [np.array([p[0],p[i],p[i+1]]) for p in fringe for i in range(1,len(p)-1)]

def tunnel(data,start,end):
    s=sbc.parse(data)
    assert len(s['parts'])==len(s['grids'])==s['bvh']['nodes']==1
    assert (s['nA'],s['nB'],s['nC'])==(677,899,900)
    assert s['gridmem']==sbc.grid_mem(s) and sbc.write_gu(s)==data
    vertices=list(iter_unpack('<4f',s['verts']))
    vertex_index={v[:3]:i for i,v in enumerate(vertices)}
    def index(v):
        key=tuple(v.astype('<f4').tolist())
        if key not in vertex_index:
            vertex_index[key]=len(vertices)
            vertices.append((*key,0.))
        return vertex_index[key]
    planes=stencil(start,end)
    tris=[];polys=[];splits=[];edited=0;untouched=0
    def raw(i):return s['tris'][32*i:32*i+32]
    def parts(i):
        nonlocal edited,untouched
        rec=raw(i)
        xyz=unpack_from('<3H',rec,12)
        t=np.array([vertices[n][:3]for n in xyz])
        if any(np.all(t@v>h) for v,h in planes):
            untouched+=1
            return None
        outside=cropped(t,planes)
        if outside is None:
            untouched+=1
            return None
        edited+=1
        normal=np.array(unpack_from('<3f',rec))
        out=[]
        for tri in outside:
            a,b,c=tri.astype('<f4').astype(float)
            n=np.cross(b-a,c-a)
            if np.linalg.norm(n)<.05:continue
            n/=np.linalg.norm(n)
            assert n@normal>.998
            ix=[index(v)for v in (a,b,c)]
            # Original face plane, winding, group and flags. New interior
            # edges are coplanar. These fragments have single-face records.
            out.append(rec[:12]+pack('<3H',*ix)+rec[18:24]+bytes(4)+rec[28:])
        return out
    for a,b,order,g in iter_unpack('<HH4sH',s['polys']):
        ids=[a] if b==65535 else [a,b]
        changed=[parts(i)for i in ids]
        if all(x is None for x in changed):
            polys.append(pack('<HH4sH',len(tris),65535 if b==65535 else len(tris)+1,order,g))
            tris.extend(raw(i)for i in ids)
        else:
            for i,p in zip(ids,changed):
                for item in ([raw(i)]if p is None else p):splits.append((item,g))
    assert edited+untouched==s['nB'] and 0<edited<60
    # Stitch short side walls into the existing boundaries. Both rails
    # end inside the original transfer region, with no wall across it.
    forward,side=planes[0][0],planes[2][0]
    root=np.array(start,dtype=float)
    root[1]=0.
    for sign in (-1,1):
        def corner(s,y):
            return root+forward*s+sign*side*172.+np.array([0,y,0])
        quad=[corner(165,-110),corner(815,-110),corner(815,295),corner(165,295)]
        for a,b,c in [(quad[0],quad[1],quad[2]),(quad[0],quad[2],quad[3])]:
            normal=-sign*side
            if np.cross(b-a,c-a)@normal<0:b,c=c,b
            splits.append((pack('<3f4HIII',*normal,index(a),index(b),index(c),2,0,0,0),2))
    for item,g in splits:
        polys.append(pack('<HH4sH',len(tris),65535,b'\xff'*4,g))
        tris.append(item)
    s.update(nA=len(polys),nB=len(tris),nC=len(vertices),
             verts=b''.join(pack('<4f',*r)for r in vertices),
             tris=b''.join(tris),polys=b''.join(polys))
    s['parts'][0]['pairs']=(0,len(polys),0,len(tris),0,len(vertices))
    s['aabb']=sbc.build_aabbs(s)
    grid=s['grids'][0]
    s['grids']=[sbc.build_grid(s,0,grid['nx'],grid['nz'])]
    out=sbc.write_gu(s)
    test=sbc.parse(out)
    assert test['gridmem']==sbc.grid_mem(test)
    assert sbc.build_aabbs(test)==test['aabb'] and sbc.write_gu(test)==out
    print(f'Area 5 wall mesh   {edited} faces trimmed, {untouched} preserved, {len(tris)} faces after splitting')
    return out
