"""Check both completed ZIPs and walk reproducible sample paths in the serialized level."""
from build12 import *
from collections import defaultdict, Counter
import xfs,math
from struct import iter_unpack

def planes(archive):
    src={}
    exits,lands={},{}
    for k,t,d in entries(archive):
        if t!=SIS:continue
        area=int(k[-8:-6])
        assert area not in src
        src[area]=d
        _,ee,aa,_=positions(d)
        for p in ee:
            tag,x,y,z,v,a,o,r,h=u('<I3fBBHff',d,p)
            assert (area,a) not in exits and v==0
            exits[area,a]=(x,y,z,r,h)
        for p in aa:
            tag,x,y,z,v,a,angle=u('<I3fBBH',d,p)
            assert (a,area) not in lands and v==0
            lands[a,area]=(x,y,z,angle)
    assert len(src)==10 and set(lands)==set(exits)|{(255,0)}
    return src,exits,lands

def compare_ground(p,meshes):
    from wua import Archive
    a=Archive(str(p))
    blob=a.read(next(k for k in a.files if k.endswith('/nativeCafe/arc/stage/m04/m04.arc')))
    areas=set()
    for i in range(u('>H',blob,6)[0]):
        name,t,n,s,p=u('>64s4I',blob,12+80*i)
        m=re.search(rb'm04a(\d\d)d-a-g00$',name.rstrip(b'\x00'))
        if not m:continue
        d=zlib.decompress(blob[p:p+n])
        idx=int(m[1])
        assert idx not in areas
        areas.add(idx)
        nparts,ng,na,nb,nc=u('>HHIII',d,16)
        off=84+80*nparts+28*na
        assert d[off:off+4]==b'CHVB'
        off+=64+112*u('>I',d,off+48)[0]
        tri=np.frombuffer(d,'>u2',nb*16,off).reshape(-1,16)[:,6:9].astype(int)
        for j in range(nparts):
            beg,count=u('>IH',d,84+80*j+52)
            start,nv=u('>IH',d,84+80*j+60)
            assert tri[beg:beg+count].max()<nv
            tri[beg:beg+count]+=start
        vertices=np.frombuffer(d,'>f4',nc*4,off+32*nb).reshape(-1,4)[:,:3]
        assert np.array_equal(vertices[tri][:,:,::2],meshes[idx,'g'][:,:,::2])
    assert areas==set(range(10))
    print('PASS   All 10 floor meshes use MH3U horizontal coordinates. The converted floor heights differ.')

def clearance(mesh,v):
    # Nearest wall at three points up the player's body.
    tri=mesh; nxt=mesh[:,[1,2,0]]
    best=1e6
    for y in (v[1]+30,v[1]+80,v[1]+150):
        mask=(tri[:,:,1]>y)!=(nxt[:,:,1]>y)
        base=tri[mask];diff=nxt[mask]-base
        cross=(base+diff*((y-base[:,1])/diff[:,1])[:,None])[:,::2].reshape(-1,2,2)
        if not len(cross):continue
        a=cross[:,0]-v[::2];e=cross[:,1]-cross[:,0]
        f=np.clip(-np.sum(a*e,axis=1)/np.maximum(.00001,np.sum(e*e,axis=1)),0,1)
        best=min(best,float(np.linalg.norm(a+e*f[:,None],axis=1).min()))
    return best

def inside(p,e):
    x,y,z,r,h=e
    return math.hypot(p[0]-x,p[2]-z)<r and y<p[1]<y+h

def walk(terrain,exits,a,start,stop,dest=None):
    pts=np.linspace(start,stop,1+max(20,math.ceil(np.linalg.norm(stop-start)/30)))
    margin=1e6;last=start[1];crossed=False
    for pt in pts:
        pt[1]=last
        pt[1]=floor(terrain[a,'g'],pt)
        assert abs(pt[1]-last)<40,(a,dest,'floor step')
        last=pt[1]
        margin=min(margin,clearance(terrain[a,'w'],pt))
        hits=[d for (i,d),e in exits.items() if i==a and inside(pt,e)]
        if hits:
            assert hits==[dest],(a,dest,'wrong area',hits)
            crossed=True
        else:assert not crossed
    assert crossed==(dest is not None)
    return margin

def monsters(records,edges):
    anchors=defaultdict(list);actors=0;special=0
    for k,t,d in records:
        if t==0x450a16e3:
            a=int(k[-2:])
            for x,y,z,kind,p,var,r,angle,v,b,w,g in iter_unpack('<3fIHHf4BI',d[12:]):
                if b: anchors[a,b].append((kind,var))
        if t==0x4bf84f6f:
            obj,=[v for v in xfs.walk(xfs.parse(d)) if v.get('mMapNo')==3 and v.get('mKind')==7]
            actors+=1
            for i,row in enumerate(obj['mAreaSelDataArray']['mpArray']):
                for j in range(1,13):
                    if row[f'A{j:02}']!=1:continue
                    assert 1<=i<=9 and 1<=j<=9
                    if (i,j)not in edges:
                        assert 'em042_00' in k
                        special+=1
    assert actors==7 and set(anchors)=={k for k in edges if 0 not in k}
    assert all(sorted(v)==[(1,0),(1,2),(2,0),(2,2)]for v in anchors.values())
    print('PASS  ',len(anchors),'non-camp monster links with four anchors each. Seven movement tables retained, including',special,'Barioth shortcuts.')

def verify(out,reference):
    if not __debug__:raise RuntimeError('Use Python with assertions enabled.')
    folder=Path(out)
    nfile,ofile=folder/PATCH,folder/RESTORE
    for zpath in (nfile,ofile):
        with ZipFile(zpath) as z:assert z.namelist()==[MAP] and z.testzip() is None
    new=get_map(nfile);old=get_map(ofile)
    assert sha(old)==BEFORE
    src=source(reference)
    assert patch(old,src)==new
    print('PASS   Both ZIPs open. Rebuild matches v12 exactly. Restore matches the v11 archive hash.')
    before=list(entries(old));after=list(entries(new))
    mods=[]
    for (name,t,d),(k,ty,v) in zip(before,after,strict=True):
        assert (name,t)==(k,ty)
        if v==d:continue
        mods.append(name)
        if t==SIS:
            items,ee,aa,rest=positions(v)
            cmp=bytearray(v)
            for p in ee:
                for lo,hi in [(p+4,p+16),(p+20,p+28)]:cmp[lo:hi]=d[lo:hi]
            for p in aa:
                if v[p+17]==255:continue
                for lo,hi in [(p+4,p+16),(p+18,p+20)]:cmp[lo:hi]=d[lo:hi]
            assert cmp==d
        else:
            assert name.endswith('a05d-a-w00')
            wall=sbc.parse(v)
            assert wall['aabb']==sbc.build_aabbs(wall) and sbc.grid_mem(wall)==wall['gridmem']
            grid=wall['grids'][0]
            assert grid['raw']==sbc.build_grid(wall,0,grid['nx'],grid['nz'])['raw']
            assert all(i<wall['nB'] and (j==65535 or j<wall['nB']) and g<wall['nG'] for i,j,o,g in iter_unpack('<HH4sH',wall['polys']))
            assert all(max(a,b,c)<wall['nC'] and g<wall['nG'] for a,b,c,g in iter_unpack('<12x4H12x',wall['tris']))
    assert len(mods)==11
    print('PASS   526 of 537 payloads identical. Only 10 area records and one Area 5 wall mesh changed. Camp start, bed, boxes, camera and projectile meshes retained.')
    terrain=collision(after)
    if str(reference).lower().endswith('.wua'):compare_ground(reference,terrain)
    _,exits,lands=planes(new)
    _,prev,points=planes(old)
    assert set(exits)==set(src)==set(prev)
    monsters(after,set(exits))
    paths=[];gaps=[];turn=[];clear=[];lift=[];interior=[]
    for (a,b),data in sorted(src.items()):
        assert exits[a,b]==data[:5]
        x,y,z,yaw=lands[a,b]
        assert (x,z,yaw)==(data[5],data[7],data[8])
        assert abs(y-floor(terrain[b,'g'],(x,y,z))-5)<.001
        lift.append(abs(y-data[6]))
        pos=np.array([x,y,z])
        gap=min(math.hypot(x-p[0],z-p[2])-p[3] for (i,j),p in exits.items() if i==b)
        assert gap>400
        gaps.append(gap)
        look=yaw*math.pi/32768
        turn.append(walk(terrain,exits,b,pos,pos+250*np.array([math.sin(look),0,math.cos(look)])))
        interior.append(walk(terrain,exits,b,pos,np.array(points[a,b][:3])))
        start=np.array(lands[b,a][:3])
        f=np.array(data[:3])-start
        f[1]=0
        f/=np.linalg.norm(f)
        o=np.array([-f[2],0,f[0]])
        # Follow the bend in the descending passage to 8. The cylinder
        # and both arrivals themselves use the original MH3U coordinates.
        angle=math.radians(-17 if (a,b)==(9,8) else 0)
        direction=f*math.cos(angle)+o*math.sin(angle)
        diff=(start-np.array(data[:3]));diff[1]=0
        dot=diff@direction
        dist=-dot-math.sqrt(dot*dot-(diff@diff-data[3]**2))
        lanes=[walk(terrain,exits,a,start,start+(dist+105)*direction+delta*o,b) for delta in (-70,0,70)]
        assert min(lanes)>80,(a,b,lanes)
        clear.extend(lanes)
        paths.append((a,b,min(lanes),gap))
    assert min(turn)>150 and min(interior)>70
    assert not any(inside(lands[255,0],e)for (a,b),e in exits.items()if a==0)
    for i in range(10):
        seen={i}
        for _ in range(10):seen|={b for a,b in exits if a in seen}
        assert len(seen)==10
    print('PASS   All 28 directional connections match both MH3U banks for trigger XYZ, radius, height, landing X/Z and heading. All rooms can reach camp.')
    print(f'PASS   All landing heights use local ground plus 5. Largest vertical adjustment from MH3U is {max(lift):.2f} map units.')
    print(f'PASS   Smallest arrival gap outside all return triggers is {min(gaps):.1f} units. No immediate return, overlapping hits on sampled routes or false start at camp.')
    print(f'PASS   {len(clear)} floor paths across trigger rims. Narrowest sampled wall margin is {min(clear):.1f} units. 28 forward walks and 28 connections to the previous interior landing points passed.')
    print('Offline geometry and data checks only. The engine, actual collision response and camera have not been run in Suyu.')
    print()
    print('From   To    Minimum approach clearance   Arrival gap')
    for a,b,margin,gap in paths:
        print(f'{a:4} {b:4} {margin:26.1f} {gap:13.1f}')
if __name__=='__main__': verify(*sys.argv[1:])
