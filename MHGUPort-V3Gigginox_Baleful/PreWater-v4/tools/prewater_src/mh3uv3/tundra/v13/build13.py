"""Apply a Tundra-only v12 to v13 update, leaving the input untouched."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from struct import pack,unpack_from as u,pack_into
from hashlib import sha256
import re,zlib,sys,math
import numpy as np
import sbc
MAP='romfs/nativeNX/loc/arc/stage/map_com/m38.arc'
PATCH='Tundra-Exits-v12-to-v13.zip'
BEFORE='e7f86a2a07c520031e7c8e8bea0dd04312128831ed290271d6f5609ecd5d1161'
SIS=0x065375d5
def sha(data):return sha256(data).hexdigest()
def get_map(p):
    p=Path(p)
    if p.is_dir():p/=MAP
    if p.suffix.lower()=='.zip':
        with ZipFile(p) as z:
            k,=[k for k in z.namelist() if k==MAP or k.endswith('/'+MAP)]
            return z.read(k)
    return p.read_bytes()
def entries(blob):
    assert u('<4sHH',blob,0)==(b'ARC\0',17,537)
    for i in range(537):
        k,t,n,size,p=u('<64s4I',blob,12+80*i)
        name=k.split(b'\0')[0].decode('ascii')
        data=zlib.decompress(blob[p:p+n])
        assert len(data)==size&0x1fffffff
        yield name,t,data
def geometry(raw):
    s=sbc.parse(raw)
    xyz=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
    idx=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9].astype(int)
    for part in s['parts']:
        _,_,start,size,base,n=part['pairs']
        assert idx[start:start+size].max()<n
        idx[start:start+size]+=base
    return xyz[idx].astype(float)
def collision(records):
    return {(int(m[1]),m[2]):geometry(data)for k,t,data in records
            if t==sbc.T_SBC and (m:=re.search(r'a(\d\d)d-a-([gw])00$',k))}
def floor(ground,point):
    x,y,z=point
    a,b,c=ground.transpose(1,0,2)
    b=b-a;c=c-a
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    with np.errstate(invalid='ignore',divide='ignore'):
        v=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/det
        w=(b[:,0]*(z-a[:,2])-b[:,2]*(x-a[:,0]))/det
        f=a[:,1]+b[:,1]*v+c[:,1]*w
        hit=(v>=-1e-6)&(w>=-1e-6)&(v+w<=1.000001)&(abs(det)>1e-6)
    if not np.any(hit):raise ValueError('No floor at the selected position')
    return float(min(f[hit],key=lambda h:abs(h-y)))
def positions(data):
    assert data[:8]==pack('<4sI',b'SIS\0',6)
    p=24
    for size in (28,28,20,24):
        n=u('<I',data,p)[0];p+=4
        yield range(p,p+size*n,size)
        p+=size*n
    assert p==len(data)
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

def save(dest,data):
    info=ZipInfo(MAP,(2026,12,28,0,0,0))
    info.external_attr=0o100644<<16
    with ZipFile(dest,'w') as z:z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(dest) as z:
        assert z.namelist()==[MAP] and z.testzip() is None and z.read(MAP)==data
    print(sha(dest.read_bytes()),dest.name)
# v11 sizes provide an upper bound. Never copy the old center onto a new
# arrival. Special cases put the center inside the clear part of a bend.
CAP={(0,1):610,(1,0):615,(1,2):615,(1,3):615,(1,8):515,
     (2,1):845,(2,3):695,(2,4):845,(2,6):845,
     (3,1):920,(3,2):920,(3,5):920,(3,6):920,
     (4,2):760,(4,5):565,(4,7):580,(5,3):670,(5,4):670,(5,6):670,(5,7):375,
     (6,2):690,(6,3):740,(6,5):740,(7,4):650,(7,5):720,
     (8,1):710,(8,9):710,(9,8):710}
GAP={(1,3):330,(4,2):315,(5,7):305,(6,2):345}
def direction(edge,cyl,land):
    # Follow the approach from the MH3U return point and angle around
    # the obstruction in Area 9. Only the center and extent change.
    p=np.array(land[:3])
    delta=np.array(cyl[:3])-p
    delta[1]=0.
    axis=delta/np.linalg.norm(delta)
    t=np.array([-axis[2],0.,axis[0]])
    angle=math.radians(-17 if edge==(9,8) else 0)
    v=axis*math.cos(angle)+t*math.sin(angle)
    dot=delta@v
    gap=dot-math.sqrt(dot*dot-delta@delta+cyl[3]**2)
    return p,v,gap
def fit(edge,cyl,land,geo):
    p,v,gap=direction(edge,cyl,land)
    a=edge[0]
    def sample(d):
        q=p+v*d
        q[1]=floor(geo[a,'g'],q)
        return q
    safe=0;last=p[1]
    front=GAP.get(edge,round(np.clip(gap-180,350,510)/5)*5)
    for d in range(0,int(front+CAP[edge])+51,10):
        q=sample(d)
        if abs(q[1]-last)>35 or clearance(geo[a,'w'],q)<125:break
        safe=d
        last=q[1]
    radius=min(CAP[edge],safe-front-35)
    # Narrow straight approach in 5 has a solid end behind the trigger.
    if edge==(5,7):radius=375
    assert 375<=radius<=920
    q=sample(front+radius)
    assert clearance(geo[a,'w'],q)>=120
    ylist=[sample(d)[1]for d in np.linspace(front,front+radius,51)]
    lo=min(ylist);hi=max(ylist)
    # Place the walked portion in the lower half of a GU-height volume
    # with headroom both above the player and below the lowest floor.
    y=round(min((lo+hi)/2-205,lo-105))
    assert lo-y>=104 and hi-y+150<=535
    return (q[0],y,q[2],radius,1100.)
def build(old):
    if sha(old)!=BEFORE:raise ValueError('Expected the v12 Tundra archive.')
    rooms,e,l=planes(old)
    assert set(e)==set(CAP)
    geo=collision(entries(old))
    cfg={k:fit(k,zone,l[k[::-1]],geo)for k,zone in e.items()}
    start=u('<I',old,88)[0]
    result=bytearray(old[:start])
    cursor=start
    for i,(name,t,data) in enumerate(entries(old)):
        p=12+80*i
        n,size,off=u('<III',old,p+68)
        assert cursor==off
        cursor+=n
        comp=old[off:cursor]
        if t==SIS:
            a=int(name[-8:-6])
            assert rooms[a]==data
            changed=bytearray(data)
            for pos in list(positions(data))[1]:
                r=cfg[a,data[pos+17]]
                pack_into('<3f',changed,pos+4,*r[:3])
                pack_into('<2f',changed,pos+20,*r[3:])
            comp=zlib.compress(changed,9)
            pack_into('<I',result,p+68,len(comp))
        pack_into('<I',result,p+76,len(result))
        result.extend(comp)
    assert cursor==len(old)
    return bytes(result)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Requires assertions.')
    if len(sys.argv)!=3:raise SystemExit('python build13.py v12.zip out')
    target=Path(sys.argv[2])
    target.mkdir(exist_ok=True,parents=True)
    original=get_map(sys.argv[1])
    updated=build(original)
    assert planes(original)[2]==planes(updated)[2]
    save(target/PATCH,updated)
