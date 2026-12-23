"""V6. Update the Coastal Volcano V5 overlay, preserving unrelated game data."""
from fields import *
from port import arc
from tower import MOD,MRL,namehash
import mod,sbc,waypoint,volcanic as vh,lanes,xfs,math,sys
V5='0fb06349546c75901d72846f4cfab429488a5d0c80b7e8032e3a8cec69291816'
UPDATE='CoastalVolcanoV6.zip'
ROOM=NX+'arc/stage/m42d/a06.arc'
COM=NX+'loc/arc/stage/map_com/m42.arc'
HUNT=NX+'loc/arc/quest/q0011265.arc'
GU=Path('scratch/gu/nativeNX')
@lru_cache(None)
def groups(stage,a,typ):
    rows=arc((GU/f'loc/arc/stage/map_com/m{stage:02}.arc').read_bytes())
    d=next(b for n,t,b in rows if n.endswith(f'a{a:02}d-a-{typ}00'))
    return np.frombuffer(sbc.parse(d)['groups'],'<u4').reshape(-1,8)

def rails(s):
    """Keep both Cafe climb faces. Replace the sloped span over the first
    shelf and short helpers with GU's paired 200-unit vertical edge strips."""
    assert len(s['parts'])==1
    vertices=list(struct.iter_unpack('<4f',s['verts']))
    tri=list(struct.iter_unpack('<3f4HI4sI',s['tris']))
    polys=list(struct.iter_unpack('<HH4sH',s['polys']))
    keep={65535:65535}
    result=[];faces=[];ridge={}
    for i,row in enumerate(tri):
        if row[6] in (6,7):continue
        keep[i]=len(result)
        result.append(row)
        if row[6]==3:
            for k in row[3:6]:
                x,y,z,p=vertices[k]
                ridge.setdefault((x,z),set()).add(y)
    assert len(ridge)==15 and all(len(v)==2 for v in ridge.values())
    for i,j,order,k in polys:
        if k not in (6,7):faces.append((keep[i],keep[j],order,k))
    extra={}
    for row in tri:
        if row[6]!=3:continue
        v=[]
        for k in row[3:6]:
            x,y,z,p=vertices[k]
            top=max(ridge[x,z])
            q=(x,top+(200. if y==top else 0.),z,p)
            if q not in extra:
                extra[q]=len(vertices);vertices.append(q)
            v.append(extra[q])
        faces.append((len(result),65535,b'\xff'*4,6))
        result.append((*row[:3],*v,6,*row[7:]))
    s['tris']=b''.join(struct.pack('<3f4HI4sI',*r) for r in result)
    s['polys']=b''.join(struct.pack('<HH4sH',*r) for r in faces)
    s['verts']=b''.join(struct.pack('<4f',*r) for r in vertices)
    s['nA'],s['nB'],s['nC']=len(faces),len(result),len(vertices)
    s['parts'][0]['pairs']=(0,s['nA'],0,s['nB'],0,s['nC'])
    bounds=np.frombuffer(s['bbox'],'<f4').reshape(2,4)
    assert np.all(np.asarray(vertices)>=bounds[0]) and np.all(np.asarray(vertices)<=bounds[1])
    grid=s['grids'][0]
    s['aabb']=sbc.build_aabbs(s)
    s['grids']=[sbc.build_grid(s,0,grid['nx'],grid['nz'])]

def collision(d,a,typ):
    s=sbc.parse(d)
    g=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
    source=geom(a,typ=='w')[2]
    if a==6:
        # Match both GU Volcano camp and the pool in Dunes.
        template=groups(8,0,'g')
        for i,k in enumerate(source):
            if k[1] not in (2,4) or k[2]&0x8000:continue
            assert (k[1],k[2]) in [(2,49),(4,0)]
            entry=template[{2:1,4:6}[int(k[1])]]
            assert tuple(entry[:3])==(0x2000000,0x1000006,k[1])
            g[i]=entry
            g[i,1]|=(k[3]&1)<<8
            if k[3]&1:assert (g[i]==groups(5,3,'g')[8]).all()
        assert list(np.where(g[:,2]==2)[0])==[0,7] and list(np.where(g[:,2]==4)[0])==[8]
    elif typ=='w':
        # Match the vertical climb face and upper edge barrier of GU Volcano.
        template=groups(8,3,'w')
        assert source[3,0]==0x40000001 and source[7,0]==0x4000043b
        assert tuple(template[7,:3])==(0x2000004,0,0x400)
        assert tuple(template[6,:3])==(0x20004f7,0,0x10001)
        assert source[6,0]==0x40000417
        g[3]=template[7];g[6]=template[6]
        g=g[:7]
        s['nG']=len(g)
        rails(s)
    else:
        # Retain the stone surface. Give the upper decks GU's ledge
        # mask and the under-ledge triangles the approach apron mask.
        assert np.all(source[[6,7],0]==0x40000001)
        assert np.all((source[[10,12,14,15],0]&0x22)==0x22)
        g[[6,7],0]=groups(8,3,'g')[5,0]
        g[[10,12,14,15],0]=groups(5,1,'g')[0,0]
        assert g[6,0]==0x2000004 and g[10,0]==0x200007b
    s['groups']=g.astype('<u4').tobytes()
    out=sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(out))==out
    return out

def gate(d):
    # Only the outbound SIS record changes. Displayed area 5 is internal 4.
    pos,r,h=next((p,r,h) for u,v,_,_,p,r,h,*_ in routes(ELF.read_bytes()) if (u,v)==(3,4))
    result=bytearray(d)
    assert d[:4]==b'SIS\0' and struct.unpack_from('<II',d,24)==(0,3)
    i,=[i for i in range(32,32+3*28,28) if d[i+17]==4]
    print('Area 3 to 5',struct.unpack_from('<3f',d,i+4),'->',pos,'r',r,'h',h)
    struct.pack_into('<3f',result,i+4,*pos)
    struct.pack_into('<2f',result,i+20,r,h)
    return bytes(result)

@lru_cache(None)
def settle(p):
    x,y,z=p
    t,ix,att=geom(6)
    if not len(vertical(t[ix==8],x,z)):return p
    h=vertical(t[(ix==0)|(ix==7)],x,z)
    if not len(h):return p
    bed=min(h,key=lambda v:abs(v-y))
    if abs(y-bed)<.02:return p
    assert -31<bed<7 and abs(y)<.02,(p,h)
    return (x,float(bed),z)

def fixed_points(d):
    rec=lanes.records(d);out=bytearray(d)
    for i,r in enumerate(rec):
        struct.pack_into('<3f',out,12+i*32,*settle(tuple(r[:3])))
    return bytes(out)

def waypoint_heights(d):
    obj=waypoint.parse(d)
    ps=[settle(node['pos']) for node in obj['nodes']]
    for node,p in zip(obj['nodes'],ps):
        node['pos']=p
        node['links']=[(i,k,(math.dist(p,ps[i])/100,*meta[1:])) for i,k,meta in node['links']]
    waypoint.bbox(obj)
    return waypoint.build(obj)

def patrol(d):
    root=xfs.parse(d)
    for o in xfs.walk(root):
        if o.get('mMapNo')!=5 or o.get('mAreaNo')!=6:continue
        for pt in vh.arr(o,'mAreaDataArray'):
            p=struct.unpack('<3f',pt['mPointPos'].to_bytes(12,'little'))
            pt['mPointPos']=int.from_bytes(struct.pack('<3f',*settle(p)),'little')
    return xfs.build(d,root)

def common(d):
    rows=[]
    for n,t,b in arc(d):
        if n.endswith('m05a03d-info'):b=gate(b)
        if n.endswith('m05a06d-a-g00'):b=collision(b,6,'g')
        if n.endswith('m05a03d-a-g00'):b=collision(b,3,'g')
        if n.endswith('m05a03d-a-w00'):b=collision(b,3,'w')
        if n=='stage/_point_pos/map05/m05a06':b=fixed_points(b)
        if n=='stage/_way_point/map05/m05a06':b=waypoint_heights(b)
        if n.startswith('enemy/area_patrol/cv42_'):b=patrol(b)
        rows.append((n,t,b))
    return pack(rows)

def hunt(d):
    rows=list(arc(d))
    n,t,b=rows[0]
    assert len(b)==32 and struct.unpack_from('<I',b,12)[0]==6
    p=struct.unpack_from('<3f',b,20)
    q=settle(p)
    assert q[1]<p[1]
    print('Pink Rathian start height',p[1],'->',q[1])
    rows[0]=(n,t,b[:20]+struct.pack('<3f',*q))
    return pack(rows)

def water_rows():
    model=next(d for n,t,d in stage(6) if t==MOD and n.endswith('-suimen'))
    mrl=next(d for n,t,d in stage(6) if t==MRL and n.endswith('-suimen'))
    om,ox,ov=struct.unpack_from('>III',model,48)
    mo=struct.unpack_from('>I',mrl,24)[0]
    tracks={}
    assert struct.unpack_from('>H',model,8)[0]==5
    for i in range(5):
        mesh=struct.unpack_from('>HHIIIIIIIIBBHHHI',model,ox+i*48)
        slot=mesh[2]>>8&4095
        name=model[om+slot*128:om+(slot+1)*128].split(b'\0')[0].decode()
        row=next(w for w in struct.iter_unpack('>15I',mrl[mo:mo+300]) if w[1]==namehash(name))
        an=mrl[row[14]:row[14]+row[12]]
        assert len(an)==92 and struct.unpack_from('>4f',an,72)==(0.,-1.,1.,1.)
        verts=np.frombuffer(model,'u1',mesh[1]*28,ov+mesh[5]+28*mesh[4]).reshape(-1,28)
        tracks[name]=(struct.unpack_from('>I',an,8)[0],struct.unpack_from('>I',an,68)[0],
                      row[3]==0xd3b1d09c,verts[:,27])
    return tracks

def gu_wave():
    # GU's native nami track. Cafe scrolls by -1 on V. The port's 1-V
    # vertex convention requires +1 in the GU animation.
    rows=arc((GU/'arc/stage/m08d/a00.arc').read_bytes())
    d=next(d for n,t,d in rows if t==MRL and n.endswith('m08a00d'))
    to,mo=struct.unpack_from('<II',d,20)
    e=struct.unpack_from('<15I',d,mo+18*60)
    tid=struct.unpack_from('<I',d,e[13]+124)[0]-1
    assert b'-nami_BM' in d[to+tid*76:to+(tid+1)*76]
    track=d[e[14]:e[14]+e[12]]
    assert len(track)==92 and e[2]==800 and e[3]==0xd3b1d18e
    assert struct.unpack_from('<4f',track,72)==(0.,1.,1.,1.)
    return e,track

def water(d):
    rows=list(arc(d))
    def index(t):return next(i for i,(n,k,_) in enumerate(rows) if n.endswith('m05a06d') and t==k)
    mi,li=index(MOD),index(MRL)
    geom=bytearray(rows[mi][2]);lib=bytearray(rows[li][2])
    obj=mod.parse(bytes(geom))
    off=struct.unpack_from('<I',geom,52)[0]
    mo=struct.unpack_from('<I',lib,24)[0]
    wr,an=gu_wave()
    tracks=water_rows()
    changed=[]
    for j,name in enumerate(obj['material_names']):
        if name not in tracks:continue
        frames,end,glint,opacity=tracks[name]
        mesh,=[x for x in obj['mesh_list'] if x['material']==j]
        assert mesh['numVertices']==len(opacity) and mesh['stride']==24 and mesh['alpha']==6
        addr=mo+j*60
        e=list(struct.unpack_from('<15I',lib,addr))
        assert e[1]==namehash(name) and e[2]==800 and e[12]==0 and e[0]==wr[0]
        if glint:
            # The generic overlay pass had dimmed the foam fivefold.
            start=off+mesh['streamOff']+mesh['vertexStart']*24+23
            assert geom[start:start+len(opacity)*24:24]==(opacity//5).tobytes()
            geom[start:start+len(opacity)*24:24]=opacity.tobytes()
            e[3]=wr[3]
        track=bytearray(an)
        struct.pack_into('<I',track,8,frames)
        struct.pack_into('<I',track,68,end)
        lib+=bytes(-len(lib)%16)
        e[12]=len(track);e[14]=len(lib)
        lib+=track
        struct.pack_into('<15I',lib,addr,*e)
        changed.append((name,frames))
    assert len(changed)==5
    print('Area 4 wave tracks',changed)
    rows[mi]=(*rows[mi][:2],bytes(geom));rows[li]=(*rows[li][:2],bytes(lib))
    return pack(rows)

def build(prior,folder):
    assert port.digest(prior)==V5
    folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(prior) as old,zipfile.ZipFile(folder/UPDATE,'w') as z:
        apply={ROOM:water,COM:common,HUNT:hunt}
        assert len(old.namelist())==247
        for path in old.namelist():
            name=path[len(ROOT):]
            raw=old.read(path)
            if name in apply:raw=apply.pop(name)(raw)
            port.write(z,name,raw)
        assert not apply
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
