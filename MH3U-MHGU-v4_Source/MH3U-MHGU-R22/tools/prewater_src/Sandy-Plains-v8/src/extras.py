"""Specialist routes for additional Sandy Plains species."""
from fields import *
import zlib,xfs,copy,huntroutes as hr,roster as rs
from port import arc
TYPES={'area_link':0x4bf84f6f,'map_info':0x197e4d7a,'area_select':0x15e98d21,'area_patrol':0x947f3c8}
FIELDS=(40,42,43,44)
NAMES={32:'em032_00',44:'em044_00',56:'em056_00',93:'em093_00'}
def selectors():
    rows=[]
    for key,ids in [('em032_00',[-(32*256+40)]),('em032_00',[69964]),
                    ('em044_00',[-(44*256+x) for x in FIELDS]),('em056_00',[-(56*256+x) for x in FIELDS]),
                    ('em093_00',[70037,70039,70040,70041]),('em001_00',[69134,69136,69137]),
                    ('em007_01',[67910,67911,67912])]:
        for (kind,t),fid in zip(TYPES.items(),ids):
            name=f'enemy/{kind}/{key}_m32'.replace('/','\\')
            rows.append(struct.pack('<iIIhH',fid,zlib.crc32(name.encode())^0xffffffff,t,-1,0))
    return b''.join(rows)
def arr(obj,field='mAreaSelDataArray'):
    v=obj[field]['mpArray']
    return v if isinstance(v,list) else [v]
def stage5(b):
    return [o for o in xfs.walk(xfs.parse(b)) if o.get('mMapNo')==5]
# Match each Dunes area to a usable Sandy Plains habitat. Where 3U has no
# corresponding species, carry over the installed DE movement probabilities.
REMAP={
 132:{1:1,2:2,3:10,4:4,7:6,10:3},
 177:{1:1,2:2,3:8,4:4,5:10,7:6,10:3},
 107:{1:4,2:6,3:8,4:9,5:10,7:7,10:3},
 176:{3:3,4:4,5:7,7:6,10:8},
 167:{1:6,3:10,4:4,5:9,7:7,10:8}}
KEYS={132:'em032_00',177:'em077_00',107:'em007_01',176:'em076_00',167:'em067_01',12:'em093_00',8:'em044_00',47:'em056_00'}
def hydrate(rows):
    for m,mapping in REMAP.items():
        raw=next(b for n,t,b in rows if n=='enemy/area_select/'+KEYS[m]+'_m32')
        tr={}
        for o in stage5(raw):
            a=mapping[o['mAreaNo']];tr[a]={}
            for e in arr(o):
                back=None if e['Status']==0 else 255 if e['Status']==4 else mapping[e['BackArea']]
                opts=[(e[f'Next{i}Rand'],mapping[e[f'Next{i}Area']]) for i in range(1,5) if e[f'Next{i}Area']!=255]
                assert sum(w for w,z in opts)==100
                tr[a][back]=opts
        hr.ADAPT[m]=tr
    for m,base in [(232,132),(507,107)]:hr.ADAPT[m]=hr.ADAPT[base]
    for m in [62,64]:assert hr.transitions(m)==hr.transitions(1)
def actor(m):return {232:132,507:107,62:1,64:1}.get(m,m)
def spawn(m):
    a,k=rs.SPAWN[m]
    src=m if m<100 else 6 if m in (132,232,107,507,167) else 1
    return a,hr.points(src)[0][a][k]
def patrol(m,b):
    root=xfs.parse(b);ar=root['RouteFindDataResource']['mpArray']
    src=[o for o in ar if o['mMapNo']==5]
    rows=[]
    ps,loops=hr.points(m)
    for a in ps:
        if m==47 and a==10:continue
        o=copy.deepcopy(src[0]);o['mAreaNo']=a
        sample=arr(o,'mAreaDataArray')[0];pts=[]
        for k in loops[a][0]:
            e=copy.deepcopy(sample);e['mPointPos']=int.from_bytes(struct.pack('<3f',*ps[a][k]),'little')
            pts.append(e)
        o['mAreaDataArray']['mpArray']=pts;rows.append(o)
    root['RouteFindDataResource']['mpArray']=[o for o in ar if o['mMapNo']<5]+rows+[o for o in ar if o['mMapNo']>5]
    return xfs.build(b,root)
def extra_rpp(a,b):
    if a==0:return b
    rec=[] if a==5 else [b[o:o+32] for o in range(12,len(b),32)]
    # Only route points for species using a given room are changed.
    mons=[m for m in KEYS if a in hr.links(m)]
    if not mons:return b
    def has(flag,dst=0):
        return any(r[12]&flag and r[26]==dst and not r[18] for r in rec)
    def put(p,flag,dst=0,yaw=0,var=0):
        p=np.array(p);p[1]=floor(a,p)
        rec.append(struct.pack('<3fIHHf4BI',*p,flag,0,var,500.,yaw,0,dst,0,0xffffffff))
    src=next(m for m in [1,12,6,47] if a in hr.points(m)[0])
    ps,loops=hr.points(src);centre=ps[a][loops[a][0][0]]
    if not has(16):put(centre,20)
    if not has(32):put(centre,32)
    for m in mons:
        if rs.SLEEP[m]==a and not has(64):
            target=hr.points(12)[0][5][4] if a==5 else centre
            put(target,64);put(target,64,var=256)
        if rs.MEAL[m]==a and not has(128):put(centre,128);put(centre,4096)
    # Resolve the same mouth from both sides, retaining 3U approach
    # coordinates when the new hunter trigger leaves a safe margin.
    from verify import obstacles
    edges=list(paths(ELF.read_bytes()))
    for z in sorted(set().union(*(hr.links(m)[a] for m in mons))):
        if has(2,z) and has(1,z):continue
        coords=next((np.array(p) for u,d,p,*_ in edges if (u,d)==(a,z)),None)
        if coords is None:coords=centre
        candidates=[]
        for ref in (12,8,47,6,1):
            ps,_=hr.points(ref)
            for p in ps.get(a,[]):
                if obstacles(a,p)<260:continue
                if any(np.linalg.norm((p-q)[::2])<radius+190 for u,d,q,radius,*_ in edges if u==a):continue
                candidates.append(p)
        ex=min(candidates,key=lambda p:np.linalg.norm(p-coords))
        yaw=round(np.arctan2(*(centre-ex)[::2])*128/np.pi)%256
        ent=ex*.85+centre*.15
        try:ent[1]=floor(a,ent)
        except ValueError:ent=ex
        if obstacles(a,ent)<260:ent=ex
        for v in (0,2):
            put(ex,10,z,(yaw+128)%256,v);put(ent,1,z,yaw,v)
    return b[:8]+struct.pack('<I',len(rec))+b''.join(rec)
def extend(rows,read):
    hydrate(rows)
    for mid,m in [(32,132),(44,8),(56,47),(93,12)]:
        source=read('arc/enemy/em093_00.arc') if mid==93 else Path(f'scratch/sp5/routes{mid}.arc').read_bytes()
        for n,t,b in arc(source):
            kind=n.split('/')[1]
            if kind not in TYPES or mid==32 and kind!='area_link':continue
            assert TYPES[kind]==t
            rows.append((n+'_m32',t,b))
    out=[];ids={v:k for k,v in KEYS.items()}
    for n,t,b in rows:
        key=n.split('/')[-1].removesuffix('_m32')
        if key in ids:
            kind=n.split('/')[1];m=ids[key]
            if kind=='area_patrol':b=patrol(m,b)
            elif kind in TYPES:b=hr.behavior(m,kind,b)
        if t==0x450a16e3:b=extra_rpp(int(n[-2:]),b)
        if t==0x5f36b659:b=hr.patrol(int(n[-2:]),b)
        out.append((n,t,b))
    assert len(set((n,t) for n,t,d in out))==len(out)
    return out
