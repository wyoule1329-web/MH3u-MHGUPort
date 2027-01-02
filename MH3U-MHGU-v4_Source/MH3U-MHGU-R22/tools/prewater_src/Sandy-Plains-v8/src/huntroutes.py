"""Read the Wii U map 2 behavior branches and translate to GU stage 5 records."""
from fields import *
import copy,re,xfs,waypoint
from collections import deque
import roster
ADAPT={}

MONSTERS={'em001_00':1,'em007_00':6,'em007_02':58}
SPAWN={1:(3,2),6:(6,7),58:(8,11)}
EAT={1:(3,4),6:(7,6),58:(7,6)}
SLEEP=10
INFO=12+86*5
def mask(areas):return sum(1<<a for a in areas)

@lru_cache(None)
def data(m):
    return {t:d for n,t,d in cafe_arc(CAFE/f'arc/enemy/em{m:03}.arc') if t in (0x3aabba02,0x3bfedd61,0x2e897056)}
def table(d):
    mid,num,off=next(struct.unpack_from('>3I',d,o) for o in range(16,16+16*int.from_bytes(d[8:12],'big'),16) if d[o:o+4]==bytes([0,0,0,2]))
    assert mid==2
    for i in range(num-1):yield struct.unpack_from('>4I',d,off+16*i)
@lru_cache(None)
def points(m):
    d=data(m)[0x3bfedd61];pts={};ids={};loops={}
    for a,c,x,y in table(d):
        ps=np.frombuffer(d,'>f4',(c>>16)*4,x).reshape(-1,4)[:,:3].astype(float)
        for p in ps:p[1]=floor(a,p)
        pts[a]=ps;ids[a]=list(d[y:y+8*(c&65535):8])
    d=data(m)[0x2e897056]
    for a,c,x,y in table(d):
        if a not in ids:continue
        loops[a]=[]
        for j in range(c-1):
            count,o=struct.unpack_from('>II',d,x+j*16)
            loops[a].append([ids[a][k] for k in d[o:o+count*3:3]])
    assert set(pts)==set(loops)
    return pts,loops
@lru_cache(None)
def transitions(m):
    if m in ADAPT:return ADAPT[m]
    # 2a 01 02 stage, 07 01 current, 22 01 previous, 4a 01 weight,
    # 03 01 destination. Do not treat the preceding action script as routing.
    d=data(m)[0x3aabba02];g,j={12:(1,6),8:(1,13),47:(0,8)}.get(m,(0,3 if m in (1,62,64) else 1));x=struct.unpack_from('>I',d,20+16*g)[0]
    k,o=struct.unpack_from('>II',d,x+16*j)
    route=d[o:o+k].split(b'\x2a\x01\x02')[-1].split(b'\x07\x02')[0]
    if m==12:
        route=d[o:o+k].split(b'\x2a\x01\x02')[-1].split(b'\x63\x02',1)[1].split(b'\x07\x02')[0]
    assert route.startswith(b'\x07\x00')
    out={}
    for block in route.split(b'\x07\x01')[1:]:
        a,body=block[0],block[1:]
        cases={}
        if body.startswith(b'\x22\x00'):
            before,other=body.split(b'\x22\x02')
            for case in before.split(b'\x22\x01')[1:]:cases[case[0]]=case[1:]
            cases[None]=other.split(b'\x22\xff')[0]
        else:cases[None]=body
        out[a]={}
        for prev,script in cases.items():
            if script.startswith(b'\x03\x01'):opts=[(100,script[2])]
            else:
                opts=re.findall(b'\x4a\x01(.)\x03\x01(.)',script,re.S)
                opts=[(w[0],z[0]) for w,z in opts]
            assert opts and sum(w for w,z in opts)==100,(m,a,prev,script)
            out[a][prev]=opts
    assert set(out)==set(points(m)[0])
    return out
@lru_cache(None)
def links(m):
    dest=transitions(m)
    adj={a:set() for a in dest}
    for a,cases in dest.items():
        for choices in cases.values():
            for _,z in choices:
                adj[a].add(z);adj[z].add(a)
    # Both tunnel mouths lead to the nest, including the injured retreat.
    if m in (6,58):adj[9].add(10);adj[10].add(9)
    return adj
def routes_from(m,a):
    paths={a:[a]};queue=deque([a]);adj=links(m)
    while queue:
        u=queue.popleft()
        for v in sorted(adj[u]):
            if v not in paths:
                paths[v]=paths[u]+[v];queue.append(v)
    assert set(paths)==set(adj)
    return paths
def selection(m,a,sample):
    cases=transitions(m)[a];rows=[]
    for prev in sorted(cases,key=lambda k:-1 if k==255 else 256 if k is None else k):
        e=copy.deepcopy(sample)
        e.update(Status=0 if prev is None else 4 if prev==255 else 2,RouteNo=0,Param=0,BackArea=255 if prev is None else prev)
        for i in range(4):
            w,z=cases[prev][i] if i<len(cases[prev]) else (255,255)
            e[f'Next{i+1}Area']=z;e[f'Next{i+1}Rand']=w
        rows.append(e)
    return rows
def behavior(m,kind,d):
    adj=links(m)
    eat=roster.MEAL[m];sleep=roster.SLEEP[m]
    if kind=='map_info':
        out=bytearray(d);out[INFO:INFO+86]=bytes(86)
        struct.pack_into('<4H',out,INFO,mask(adj),1<<eat,1<<sleep,0)
        # Map original GU/DE species stay times to like-purpose areas.
        for a in adj:
            src={1:1,2:2,3:4,4:3,5:5,6:1,7:7,8:2,9:10,10:5}[a]
            o=INFO+8+6*a;p=INFO+8+6*src
            out[o:o+6]=d[p:p+6]
            if not all(struct.unpack_from('<3H',out,o)):
                alt=next(d[INFO+8+i*6:INFO+14+i*6] for i in range(1,12) if all(struct.unpack_from('<3H',d,INFO+8+6*i)))
                out[o:o+6]=alt
        return bytes(out)
    root=xfs.parse(d);mine=[o for o in xfs.walk(root) if o.get('mMapNo')==5]
    if kind=='area_link':
        assert mine and any(o['mKind']&1 for o in mine) and any(o['mKind']&4 for o in mine)
        for o in mine:
            for a,row in enumerate(o['mAreaSelDataArray']['mpArray']):
                hops={a:0}
                if a in adj:
                    paths=routes_from(m,a)
                    if o['mKind']==4:hops={c:j for j,c in enumerate(paths[sleep])}
                    else:hops={c:len(path)-1 for c,path in paths.items()}
                for c in range(1,13):row[f'A{c:02}']=hops.get(c,255)
    else:
        assert kind=='area_select'
        arr=root['RouteFindDataResource']['mpArray']
        sample=mine[0]['mAreaSelDataArray']['mpArray']
        if isinstance(sample,list):sample=sample[0]
        out=[]
        for a in sorted(adj):
            o=copy.deepcopy(mine[0])
            o['mAreaNo']=a
            o['mAreaSelDataArray']['mpArray']=selection(m,a,sample)
            out.append(o)
        root['RouteFindDataResource']['mpArray']=[o for o in arr if o['mMapNo']<5]+out+[o for o in arr if o['mMapNo']>5]
    result=xfs.build(d,root)
    assert xfs.build(result,xfs.parse(result))==result
    return result

# Closest safe positions at each end of the Wii U burrow lanes. Use an
# interior mate instead of the three points on a hunter transition cylinder.
DIG={4:{6:0,9:3},6:{4:0,7:1,8:2},7:{6:0,8:1},8:{6:0,7:6,9:7,10:3},
     9:{4:6,8:0,10:1},10:{8:4,9:5}}
def positions(a,d):
    hunt=[m for m in (1,6) if a in links(m)]
    if not hunt:return d
    rec=[]
    def put(p,f,dst=0,var=0,yaw=0,group=0xffffffff):
        p=np.array(p,dtype=float);p[1]=floor(a,p)
        rec.append(struct.pack('<3fIHHf4BI',*p,f,0,var,500. if f<64 else 300.,yaw,0,dst,0,group))
    if 1 in hunt:
        p=points(1)[0][a];i={1:1,2:0,3:1,4:1,6:1,7:1,8:1,10:0}[a]
        put(p[i],4);put(p[0],16)
        if a==3:put(p[4],128);put(p[4],4096)
    if 6 in hunt:
        p=points(6)[0][a];assert set(DIG[a])==links(6)[a]
        put(p[{4:2,6:3,7:2,8:4,9:2,10:3}[a]],32)
        if a==7:put(p[6],128);put(p[6],4096)
        for dest,ix in DIG[a].items():
            pos=p[ix];inside=p[points(6)[1][a][0][0]]
            yaw=round(np.arctan2(*(inside-pos)[::2])*128/np.pi)%256
            for var in (0,2):
                put(pos,10,dest,var,(yaw+128)%256)
                put(pos*.78+inside*.22,1,dest,var,yaw)
    if a==SLEEP:
        # The default and second rest positions from the Cafe rest branches.
        put(points(1)[0][a][4],64);put(points(6)[0][a][7],64,var=256)
    return d[:8]+struct.pack('<I',len(rec))+b''.join(rec)
def patrol(a,d):
    coords=[];edges=set()
    def vertex(p):
        p=tuple(p)
        if p not in coords:coords.append(p)
        return coords.index(p)
    for m in (1,6,12,47,8):
        if a not in links(m):continue
        ps,loops=points(m)
        for route in loops[a]:
            v=[vertex(ps[a][i]) for i in route]
            edges.update(tuple(sorted((x,y))) for x,y in zip(v,v[1:]) if x!=y)
    if not coords:return d
    # Join the two species' networks into the stage's one GU waypoint grid.
    dist=np.linalg.norm(np.array(coords)[:,None]-np.array(coords)[None,:],axis=2)
    seen={0}
    while len(seen)<len(coords):
        for x,y in sorted(edges):
            if x in seen or y in seen:seen|={x,y}
        if len(seen)==len(coords):break
        _,x,y=min((dist[x,y],x,y) for x in seen for y in range(len(coords)) if y not in seen)
        edges.add(tuple(sorted((x,y))));seen.add(y)
    return waypoint.build(waypoint.make(coords,sorted(edges)))
def convert(rows):
    assert transitions(6)==transitions(58)
    assert points(6)[1]==points(58)[1]
    for a,p in points(6)[0].items():assert np.allclose(p,points(58)[0][a])
    changed=0
    for n,t,d in rows:
        key=n.split('/')[-1].removesuffix('_m32')
        if key in MONSTERS:
            d=behavior(MONSTERS[key],n.split('/')[1],d);changed+=1
        elif t==0x450a16e3:d=positions(int(n[-2:]),d)
        elif t==0x5f36b659:d=patrol(int(n[-2:]),d)
        yield n,t,d
    assert changed==9
