"""Area 5 paths around the two intact rock formations."""
from fields import *
import lanes,navigation,waypoint
from scipy.spatial import ConvexHull
from itertools import combinations
MARGIN=510
@lru_cache(None)
def hulls():
    t,g,attr=geom(4,True)
    return [ConvexHull(t[attr[g,3]>>8==mask].reshape(-1,3)[:,::2]).equations for mask in (1,2)]

def space(p,q):
    # Both endpoints must clear the SAME supporting plane, guaranteeing
    # the lower bound for the entire segment including its interior.
    pair=np.stack([p,q])[:,::2]
    return min(float((pair@h[:,:2].T+h[:,2]).min(0).max()) for h in hulls())

def safe(p,q):
    return (space(p,q)>=MARGIN and navigation.visible(4,p,q)
            and all(lanes.clear(4,p,q,s) for s in (50,90,110)))

def point(xz):
    x,z=xz
    return lanes.snapped(4,(x,0.,z)).astype('<f4').astype(float)

# Integers index each monster's V6 patrol. Keep its original destinations
# where there is room. Every loop includes the return to its first stop.
S=(0,3450)
W=(-1250,1550)
M=(-1140,430)
E=(1890,2260)
B=(1120,600)
C=(80,152)
N=(-1120,-1950)
PLAN={
    7:[0,S,1,S],
    9:[0,S,1,S,2,W,M,3,M,W],
    19:[0,S,1,E,(1676,1526),B,C,3,M,W],
    44:[0,S,1,(1820,2910),E,2,B,C,3,M,W],
    72:[0,W,M,(-880,-905),M,W],
    74:[0,W,M,2,M,W],
}

def route(m,original):
    pts=[np.array(original[j],dtype='<f4').astype(float) if isinstance(j,int) else point(j) for j in PLAN[m]]
    for p,q in zip(pts,pts[1:]+pts[:1]):
        assert safe(p,q),(m,p,q,space(p,q))
    return pts

def network(b):
    import volcanic as vh
    nodes=waypoint.parse(b)['nodes']
    ps=[np.array(n['pos']) for n in nodes]
    # Relocate the two unsafe nodes. Keep the source spawn IDs and
    # paired arrival/departure nodes for all four connecting rooms.
    assert [i for i,p in enumerate(ps) if space(p,p)<MARGIN]==[5,22]
    ps[5]=point(S)
    ps[22]=point(M)
    def add(p):
        near=min(range(len(ps)),key=lambda i:lanes.dist(ps[i],p))
        if lanes.dist(ps[near],p)<35:return near
        ps.append(p)
        return len(ps)-1
    add(point(N))
    keep=set()
    def link(i,j):
        if i==j:return
        a,b=sorted([i,j])
        if (a,b) not in keep and safe(ps[a],ps[b]):keep.add((a,b))
    for n in nodes:
        i=n['id']
        for j,*_ in n['links']:
            if i<j and {i,j}.isdisjoint([5,22]):link(i,j)
    for m in PLAN:
        ids=list(map(add,vh.patrol(m,4)))
        for i,j in zip(ids,ids[1:]+ids[:1]):
            link(i,j)
            assert tuple(sorted((i,j))) in keep,(i,j)
    def component(i):
        seen={i}
        while True:
            before=len(seen)
            for u,v in keep:
                if u in seen or v in seen:seen.update((u,v))
            if len(seen)==before:return seen
    for dist,i,j in sorted((lanes.dist(ps[i],ps[j]),i,j) for i,j in combinations(range(len(ps)),2)):
        if dist>2750:break
        if (j not in component(i) or dist<1400 and min(sum(k in e for e in keep) for k in (i,j))<2):
            link(i,j)
    missing=set(range(len(ps)))-component(0)
    assert not missing,[(i,ps[i]) for i in missing]
    return waypoint.build(waypoint.make(ps,sorted(keep)))
