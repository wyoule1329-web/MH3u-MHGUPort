"""GU area handoffs. Keep the original room numbers, XFS choices and time budgets."""
from fields import *
import waypoint,math
from navigation import obstacles
import navigation


FMT='<3fIHHfhBBI'
def records(d):
    assert d[:4]==b'RPP\0' and len(d)==12+32*int.from_bytes(d[8:12],'little')
    return list(struct.iter_unpack(FMT,d[12:]))
def point(pos,flags,var,angle,z):
    return (*pos,flags,0,var,500.,(angle+180)%360-180,z,0,0xffffffff)

@lru_cache(None)
def portals():
    return {(a,b):np.array(p) for a,b,p,*rest in paths(ELF.read_bytes())}
def dist(p,r):
    return float(np.linalg.norm((np.asarray(p)-r)[::2]))
def snapped(a,p):
    p=np.array(p,float)
    p[1]=floor(a,p)
    return p

@lru_cache(None)
def sample(a,x,y,z):
    try:p=snapped(a,(x,y,z))
    except ValueError:return None
    if abs(p[1]-y)>120 or obstacles(a,p)<235 or navigation.sample(a,*p) is None:return None
    return p

def clear(a,p,r,spacing=110):
    last=p[1]
    for t in np.linspace(0,1,2+int(dist(p,r)//spacing))[1:]:
        q=sample(a,*(p+t*(r-p)))
        if q is None or abs(q[1]-last)>92:return False
        last=q[1]
    return True

def mouth(a,z,p,inside,prior):
    # The original exit is on the inside lip of the 3U mouth. Leave the far
    # point on the lip. Step back onto an open floor for the approach point.
    portal=portals().get((a,z))
    if portal is not None:
        vec=(p-portal)[::2]
    else:
        vec=(inside-p)[::2]
        if np.linalg.norm(vec)<100:vec=-p[::2]
    angle=math.atan2(*vec)
    # A handful of V5 exit markers were at one spot for several different
    # neighbours. Give them their own approach direction where possible.
    best=None
    for delta in (0,25,-25,50,-50,75,-75,100,-100,130,-130,180):
        yaw=round(math.degrees(angle))+delta
        rad=math.radians(yaw)
        vec=np.array([math.sin(rad),0.,math.cos(rad)])
        for length in (660,500,380,310):
            try:e=snapped(a,p+vec*length)
            except ValueError:continue
            if abs(e[1]-p[1])>190 or obstacles(a,e)<315:continue
            if not clear(a,p,e):continue
            score=length-abs(delta)*4+min(0,min([dist(e,u)-480 for u in prior]+[0]))*3
            if best is None or score>best[0]:best=(score,e,yaw)
            break
        if best and best[0]>=560:break
    assert best,(a,z,p)
    return best[1:]

def repair(a,d):
    original=records(d)
    inward={r[8]:np.array(r[:3]) for r in original if r[3]&1 and r[5]==0}
    outward={r[8]:np.array(r[:3]) for r in original if r[3]&2 and r[5]==0}
    assert inward.keys()==outward.keys()
    other=[r for r in original if not r[3]&3]
    lanes=[]
    for z,far in outward.items():
        edge,yaw=mouth(a,z,far,inward[z],lanes)
        lanes.append(edge)
        other += [point(far,1,0,yaw,z), point(edge,1,2,yaw,z),
                  point(edge,10,0,yaw+180,z),point(far,10,2,yaw+180,z)]
    # Keep the 3U fixed landing, takeoff, surfacing, feeding and rest points.
    return d[:8]+struct.pack('<I',len(other))+b''.join(struct.pack(FMT,*r) for r in other),lanes

def network(a,d,lanes):
    w=waypoint.parse(d)
    ps=[np.array(n['pos']) for n in w['nodes']]
    keep=set()
    for n in w['nodes']:
        i=n['id']
        for j,*_ in n['links']:
            if i<j and clear(a,ps[i],ps[j]):keep.add((i,j))
    original=len(ps)
    removed=sum(len(x['links']) for x in w['nodes'])//2-len(keep)
    for edge in lanes:
        if not any(dist(edge,p)<350 and clear(a,edge,p) for p in ps):ps.append(edge)
    # Preserve safe patrol links and connect all new stops by short,
    # floor-tested legs. Avoid a direct crossing through cliffs or walls.
    def component():
        reach={0}
        while True:
            before=len(reach)
            for i,j in keep:
                if i in reach or j in reach:reach.update((i,j))
            if len(reach)==before:return reach
    reach=component()
    for _,i,j in sorted((dist(p,ps[j]),i,j) for i,p in enumerate(ps) for j in range(i+1,len(ps))):
        if len(reach)==len(ps):break
        if i in reach and j in reach:continue
        if clear(a,ps[i],ps[j]):
            keep.add((i,j));reach=component()
    print('Room',DISPLAY[a],'old nodes',original,'new',len(ps),'removed links',removed,'unreachable',[(j,ps[j].round().tolist()) for j in set(range(len(ps)))-reach],flush=True)
    assert len(reach)==len(ps)
    return waypoint.build(waypoint.make(ps,sorted(keep)))

def upgrade(rows):
    pp={};out=[]
    for n,t,d in rows:
        if t==0x450a16e3 and 1<=int(n[-2:])<=10:
            a=int(n[-2:]);pp[a]=repair(a,d)
    for n,t,d in rows:
        if t in (0x450a16e3,0x5f36b659) and 1<=int(n[-2:])<=10:
            a=int(n[-2:])
            d=pp[a][0] if t==0x450a16e3 else network(a,d,pp[a][1])
        out.append((n,t,d))
    assert len(pp)==10
    return out
