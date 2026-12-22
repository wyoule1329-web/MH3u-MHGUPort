"""Quest definitions. Wii U IDs are distinct from GU actor IDs and DE variants."""
from fields import *
from port import arc
import waypoint,xfs,copy,navigation,re
from collections import deque
from functools import lru_cache
import lanes
# key = Cafe actor. MHGU quest, name, internal start, meal, nest, rank.
H={
 44:(11202,'Volvidon',4,3,6,12),
 1:(11210,'Rathian',3,1,8,12),
 62:(11260,'Pink Rathian',6,1,8,12),
 2:(11357,'Rathalos',8,1,8,13),
 64:(11397,'Azure Rathalos',5,1,8,13),
 9:(11303,'Uragaan',5,4,6,13),
 19:(11402,'Agnaktor',7,7,9,14),
 74:(11466,'Brachydios',4,5,8,14),
 72:(11427,'Stygian Zinogre',8,4,7,14),
 7:(11410,'Deviljho',3,1,6,14),
 71:(11421,'Savage Deviljho',7,1,6,14),
 63:(11419,'Gold Rathian',8,1,8,14),
 65:(11418,'Silver Rathalos',3,1,8,14)}
QIDS=dict(enumerate(H,11263))
FAM={1:1,2:1,62:1,63:1,64:1,65:1,7:7,71:7,9:9,19:19,44:44,72:72,74:74}
SCRIPTS={1:(0,3),7:(0,11),9:(1,19),19:(1,33),44:(1,32),72:(1,41),74:(1,13)}
INFO=12+86*5
def mask(areas):return sum(1<<a for a in areas)
@lru_cache(None)
def data(m):
    return {t:d for n,t,d in cafe_arc(CAFE/f'arc/enemy/em{m:03}.arc') if t in (0x3aabba02,0x3bfedd61,0x2e897056)}
def table(d):
    mid,num,off=next(struct.unpack_from('>3I',d,o) for o in range(16,16+16*int.from_bytes(d[8:12],'big'),16) if d[o:o+4]==bytes([0,0,0,5]))
    assert mid==5
    for i in range(num-1):yield struct.unpack_from('>4I',d,off+16*i)
@lru_cache(None)
def points(m):
    d=data(m)[0x3bfedd61];pts={};ids={};loops={}
    for a,c,x,y in table(d):
        ps=np.frombuffer(d,'>f4',(c>>16)*4,x).reshape(-1,4)[:,:3].astype(float)
        for p in ps:
            try:p[1]=floor(a,p)
            except ValueError:pass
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
    # 2a 01 05 stage, 07 01 current, 22 01 previous, 4a 01 weight,
    # 03 01 destination. Do not treat the preceding action script as routing.
    d=data(m)[0x3aabba02];g,j=SCRIPTS[FAM[m]];x=struct.unpack_from('>I',d,20+16*g)[0]
    k,o=struct.unpack_from('>II',d,x+16*j)
    route=d[o:o+k].split(b'\x2a\x01\x05')[-1].split(b'\x07\x02')[0]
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
                opts=re.findall(b'\x4a\x01(.)(?:\x06..)*\x03\x01(.)',script,re.S)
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

# GU index, target, loaded actor and the DE quest with the matching owner.
IDENT={44:(62,62),1:(1,1),2:(2,2),62:(257,1),63:(513,513),64:(258,2),
       65:(514,514),7:(43,43),71:(1323,1323),9:(45,45),19:(49,49),
       72:(313,57),74:(63,63)}
OWNERS={62:'pink_rathian',64:'azure_rathalos',72:'stygian_zinogre'}
TYPES={'area_link':0x4bf84f6f,'area_eat':0x56d892d0,'map_info':0x197e4d7a,'area_select':0x15e98d21,'area_patrol':0x947f3c8}
def routepath(m,kind):
    return f'enemy/{kind}/cv42_{FAM[m]:03}'
def arr(o,field='mAreaSelDataArray'):
    a=o[field]['mpArray']
    return a if isinstance(a,list) else [a]
def stage5(b):
    return [o for o in xfs.walk(xfs.parse(b)) if o.get('mMapNo')==5]

@lru_cache(None)
def safe(a):
    # Sample the Cafe patrol first, then the rest of the species' route points.
    good=[];seen=set()
    for m in SCRIPTS:
        if a not in links(m):continue
        ps,loops=points(m)
        for i in [k for loop in loops[a] for k in loop]+list(range(len(ps[a]))):
            p=ps[a][i]
            if tuple(p) in seen:continue
            seen.add(tuple(p))
            # Isolated lava shelves in the port. A ground patrol cannot cross these.
            if (a,round(p[0]),round(p[2])) in {(7,4394,-6404),(8,-5351,77),(8,2574,-1883),(8,2650,-1963),(8,-4558,1076),(8,-2883,-4286)}:continue
            if lanes.sample(a,*p) is None or navigation.obstacles(a,p)<305:continue
            if any(lanes.dist(p,g)<r+240 for u,v,g,r,*_ in paths_cached() if u==a):continue
            good.append(p)
    assert len(good)>=2
    return good
@lru_cache(None)
def paths_cached():return list(paths(ELF.read_bytes()))
@lru_cache(None)
def patrol(m,a):
    ps,loops=points(m)
    out=[]
    for i in loops[a][0]:
        p=min(safe(a),key=lambda p:lanes.dist(p,ps[a][i]))
        if not out or lanes.dist(out[-1],p)>100:out.append(p)
    if len(out)<2:out.append(max(safe(a),key=lambda p:lanes.dist(p,out[0])))
    fixed=[]
    for p,q in zip(out,out[1:]+out[:1]):
        fixed.append(p)
        if not navigation.visible(a,p,q):
            via=[v for v in out if navigation.visible(a,p,v) and navigation.visible(a,v,q)]
            fixed.append(min(via,key=lambda v:lanes.dist(p,v)+lanes.dist(v,q)))
    assert all(navigation.visible(a,p,q) for p,q in zip(fixed,fixed[1:]+fixed[:1]))
    if a==4:
        import patrol5
        return patrol5.route(FAM[m],fixed)
    return fixed
@lru_cache(None)
def spawn(m):
    a=H[m][2];ps,_=points(m)
    options=[p for p in safe(a) if navigation.obstacles(a,p)>605]
    reference=patrol(m,a)
    assert options,(m,a)
    def score(p):
        near=min(lanes.dist(p,q) for q in reference)
        native=min(lanes.dist(p,q) for q in ps[a])
        return min(1500,navigation.obstacles(a,p))-near*.7-native
    return a,max(options,key=score)

def plan(a):
    """V6 paired ingoing and outgoing anchors, in room-local coordinates."""
    rec=[];stops=[];far=[];edge=[]
    def store(p,flags,var=0):
        rec.append(lanes.point(p,flags,var,0,0))
        stops.append(p)
    actors=[m for m in SCRIPTS if a in links(m)]
    pool=safe(a)
    for m in actors:
        stops.extend(patrol(m,a))
    for m in H:
        if H[m][2]==a:stops.append(spawn(m)[1])
    center=max(pool,key=lambda p:navigation.obstacles(a,p))
    store(center,4|16);store(center,32)
    if any(H[m][4]==a for m in actors):
        store(center,64);store(center,64,256)
    if any(H[m][3]==a for m in actors):
        store(center,128);store(center,4096)
    for z in sorted(set.union(*(links(m)[a] for m in actors))):
        portal=lanes.portals().get((a,z))
        def score(p):
            weight=lanes.dist(p,portal) if portal is not None else lanes.dist(p,center)*.15
            if far:weight+=6*max(0,720-min(lanes.dist(p,q) for q in far))
            return weight
        for p in sorted(pool,key=score):
            if any(lanes.dist(p,q)<330 for q in far):continue
            try:approach,yaw=lanes.mouth(a,z,p,center,edge)
            except AssertionError:continue
            if not lanes.clear(a,p,approach,50) or not navigation.visible(a,p,approach):continue
            if any(lanes.dist(approach,g)<r+120 for u,v,g,r,*_ in paths_cached() if u==a):continue
            if any(lanes.dist(approach,q)<290 for q in edge):continue
            break
        else:raise ValueError(('no lane',a,z))
        rec.extend([lanes.point(p,1,0,yaw,z),lanes.point(approach,1,2,yaw,z),
                    lanes.point(approach,10,0,yaw+180,z),lanes.point(p,10,2,yaw+180,z)])
        far.append(p);edge.append(approach);stops.extend([p,approach])
    return rec,stops

def network(a,d,stops):
    # Retain V4's small-monster graph. Join each new node by a path on
    # walkable ground. Test the segments against both floor and walls.
    w=waypoint.parse(d)
    ps=[np.array(n['pos']) for n in w['nodes']]
    pairs={tuple(sorted((i,j))) for i,n in enumerate(w['nodes']) for j,*_ in n['links']}
    for p in stops:
        if not any(lanes.dist(p,v)<70 for v in ps):ps.append(p.copy())
    def connect():
        roots=list(range(len(ps)))
        def union(i,j):
            x,y=roots[i],roots[j]
            if x!=y:roots[:]=[x if r==y else r for r in roots]
        for i,j in pairs:union(i,j)
        for length,i,j in sorted((lanes.dist(p,ps[j]),i,j) for i,p in enumerate(ps) for j in range(i+1,len(ps))):
            if len(set(roots))==1:break
            if roots[i]==roots[j]:continue
            if navigation.visible(a,ps[i],ps[j]):
                pairs.add((i,j));union(i,j)
        return roots
    roots=connect()
    if len(set(roots))>1:
        for v in safe(a):
            if not any(lanes.dist(p,v)<270 for p in ps):ps.append(v)
        roots=connect()
    assert len(set(roots))==1,(a,[(i,p.astype(int)) for i,p in enumerate(ps) if roots[i]!=roots[0]])
    print('Area',DISPLAY[a],len(ps),'points',len(pairs),'clear links')
    return waypoint.build(waypoint.make(ps,sorted(pairs)))
def template():
    return {n.split('/')[1]:b for n,t,b in arc(Path('scratch/sp5/routes44.arc').read_bytes()) if n.split('/')[1] in TYPES}

def timers(read):
    # Read the installed GU Volcano blocks. Arc 14 of Uragaan keeps
    # Crystalbeard's schedule. Use it for regular Uragaan on this map.
    donors={1:'002_15',7:'043_15',9:'045_14',19:'049_01',74:'063_15'}
    data={}
    for m,key in donors.items():
        b=next(b for n,t,b in arc(read('arc/enemy/em'+key+'.arc')) if t==TYPES['map_info'])
        clocks=[struct.unpack_from('<3H',b,12+86*8+8+6*a) for a in range(1,13)]
        data[m]=[v for v in clocks if min(v)>0]
        assert data[m]
    data[72]=data[74]
    data[44]=[(90,40,240),(90,30,210),(90,30,180),(60,40,180)]
    return data

def behavior(m,kind,d,clocks):
    adj=links(m)
    eat,sleep=H[m][3:5]
    assert eat in adj and sleep in adj
    if kind=='map_info':
        out=bytearray(d);out[INFO:INFO+86]=bytes(86)
        struct.pack_into('<4H',out,INFO,mask(adj),1<<eat,1<<sleep,0)
        for i,a in enumerate(sorted(adj)):
            struct.pack_into('<3H',out,INFO+8+6*a,*clocks[i%len(clocks)])
        return bytes(out)
    if kind=='area_eat':return d
    root=xfs.parse(d);mine=[o for o in xfs.walk(root) if o.get('mMapNo')==5]
    if kind=='area_patrol':
        out=[]
        for a in sorted(adj):
            o=copy.deepcopy(mine[0]);o['mAreaNo']=a
            sample=arr(o,'mAreaDataArray')[0];pts=[]
            for p in patrol(m,a):
                e=copy.deepcopy(sample);e['mPointPos']=int.from_bytes(struct.pack('<3f',*p),'little')
                pts.append(e)
            o['mAreaDataArray']['mpArray']=pts;out.append(o)
        root['RouteFindDataResource']['mpArray']=out
    elif kind=='area_link':
        assert {o['mKind'] for o in mine}=={1,2,4}
        for o in mine:
            for a,row in enumerate(arr(o)):
                hops={a:0}
                if a in adj:
                    paths=routes_from(m,a)
                    if o['mKind']==4:hops={c:j for j,c in enumerate(paths[sleep])}
                    else:hops={c:len(path)-1 for c,path in paths.items()}
                for c in range(1,13):row[f'A{c:02}']=hops.get(c,255)
    else:
        assert kind=='area_select'
        sample=arr(mine[0])[0]
        out=[]
        for a in sorted(adj):
            o=copy.deepcopy(mine[0]);o['mAreaNo']=a
            o['mAreaSelDataArray']['mpArray']=selection(m,a,sample)
            out.append(o)
        root['RouteFindDataResource']['mpArray']=out
    result=xfs.build(d,root)
    assert xfs.build(result,xfs.parse(result))==result
    return result

def common(d,read):
    rows=[];rpp={}
    for m in H:
        assert transitions(m)==transitions(FAM[m])
        a,p=spawn(m)
        assert a in links(m)
    for a in range(1,10):rpp[a]=plan(a)
    for name,t,b in arc(d):
        if t in (0x450a16e3,0x5f36b659) and int(name[-2:]) in rpp:
            a=int(name[-2:]);rec,stops=rpp[a]
            if t==0x450a16e3:
                b=b[:8]+struct.pack('<I',len(rec))+b''.join(struct.pack(lanes.FMT,*r) for r in rec)
            else:b=network(a,b,stops)
        rows.append((name,t,b))
    clock=timers(read);tpl=template()
    for m in SCRIPTS:
        for name,t in TYPES.items():
            rows.append((routepath(m,name),t,behavior(m,name,tpl[name],clock[m])))
    assert len(set((n,t)for n,t,b in rows))==len(rows)
    return pack(rows)
