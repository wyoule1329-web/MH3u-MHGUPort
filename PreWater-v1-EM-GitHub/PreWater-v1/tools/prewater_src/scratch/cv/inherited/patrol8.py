"""Avoid intact Area 8 formations during patrols and area departures."""
from fields import *
import waypoint,extras,xfs,lanes,copy
from scipy.spatial import ConvexHull
from itertools import combinations
@lru_cache(None)
def hulls():
    t,g,attr=geom(6,True)
    polys=[]
    for mask in (1,2,4,8):
        points=t[attr[g,3]>>8==mask].reshape(-1,3)[:,::2]
        hull=ConvexHull(points)
        polys.append(hull.equations)
    return polys
def space(p,q):
    # Lower bound on distance to every hull for the entire leg. Each
    # plane has outward unit normal. Even the closest end must clear it.
    pair=np.stack([p,q])[:,::2]
    return min(float((pair@h[:,:2].T+h[:,2]).min(0).max()) for h in hulls())
def pt(xz):
    x,z=xz
    return lanes.snapped(6,(x,0.,z))
LEFT=(-2590,-360);WEST=(-2510,740);NW=(-3590,-1870);SW=(-1970,1280)
BRIDGE=(-680,1340);EAST=(1420,640);OPEN=(600,1300);CENTER=(190,-720);NORTH=(-1010,-754)
ROUTES={
    ('_map05',0):[EAST,OPEN,BRIDGE,SW,WEST,LEFT,NORTH,CENTER],
    ('_map05',1):[CENTER,NORTH,LEFT,WEST,SW,BRIDGE,OPEN,EAST],
    ('_map05',30):[CENTER,EAST,OPEN,BRIDGE,OPEN,EAST],
    ('em044_00_m32',127):[LEFT,SW,BRIDGE,EAST,CENTER,NORTH],
    ('em056_00_m32',0):[WEST,LEFT,NORTH,CENTER,EAST,OPEN,BRIDGE,SW],
    ('em093_00_m32',127):[EAST,CENTER,NORTH,LEFT,NW,LEFT,WEST,SW,BRIDGE,OPEN]}
def reroute(n,b):
    root=xfs.parse(b);count=0
    for o in list(xfs.walk(root)):
        if o.get('mMapNo')!=5 or o.get('mAreaNo')!=6:continue
        k=n.split('/')[-1],o['mIndex']
        if k not in ROUTES:continue
        orig=extras.arr(o,'mAreaDataArray')
        assert len(orig)==len(ROUTES[k]) or all(e['mFlag']==0 for e in orig)
        out=[]
        for j,xz in enumerate(ROUTES[k]):
            e=copy.deepcopy(orig[j%len(orig)])
            e['mPointPos']=int.from_bytes(struct.pack('<3f',*pt(xz)),'little')
            out.append(e)
        o['mAreaDataArray']['mpArray']=out;count+=1
    if not count:return b
    res=xfs.build(b,root)
    assert xfs.build(res,xfs.parse(res))==res
    return res

def network(b):
    old=waypoint.parse(b)['nodes']
    ps=[np.array(n['pos']) for n in old]
    for route in ROUTES.values():
        for p in map(pt,route):
            if not any(lanes.dist(p,q)<200 for q in ps):ps.append(p)
    keep=set()
    for n in old:
        i=n['id']
        for j,*_ in n['links']:
            if i<j and space(ps[i],ps[j])>=510:keep.add((i,j))
    def group(i):
        seen={i}
        while True:
            before=len(seen)
            for j,k in keep:
                if j in seen or k in seen:seen.update([j,k])
            if len(seen)==before:return seen
    def allow(i,j):
        return space(ps[i],ps[j])>=510 and all(lanes.clear(6,ps[i],ps[j],k) for k in (60,90,110))
    for d,i,j in sorted((lanes.dist(ps[i],ps[j]),i,j) for i,j in combinations(range(len(ps)),2)):
        if d>2700:break
        if (j not in group(i) or d<1450 and min(sum(k in e for e in keep) for k in (i,j))<2) and allow(i,j):
            keep.add((i,j))
    missing=set(range(len(ps)))-group(0)
    assert not missing,[(j,ps[j],space(ps[j],ps[j])) for j in missing]
    return waypoint.build(waypoint.make(ps,sorted(keep)))
