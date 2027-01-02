from build import *
from functools import lru_cache
CAFE=Path('scratch/3u')
ELF=Path('scratch/3u.elf')
@lru_cache(None)
def stage(a=None):
    return list(cafe_arc(CAFE/('arc/stage/m02/m02'+('' if a is None else f'a{a:02}')+'.arc')))
def routes(elf):
    o=0xfab158
    for a in range(12):
        assert struct.unpack_from('>I',elf,0xfaad30+4*a)[0]==o-0xde4360+0x10000000
        while elf[o]!=255:
            dest,var,flag,x,y,z,r,h,_,_,_,tx,ty,tz,yaw=struct.unpack_from('>BBH11fI',elf,o)
            yield a,dest,var,flag,(x,y,z),r,h,(tx,ty,tz),yaw
            o+=52
        o+=52
    assert o==0xfabbe8
def sb(a,wall=False):
    return next(b for n,t,b in stage() if n.endswith(f'm02a{a:02}d-a-'+('w00' if wall else 'g00')))
@lru_cache(None)
def geom(a,wall=False):
    b=sb(a,wall)
    p,g,na,nb,nc=struct.unpack_from('>HHIII',b,16)
    o=0xa4+28*na+176
    idx=np.frombuffer(b,'>u2',nb*16,o).reshape(-1,16)[:,6:10].astype(int)
    v=np.frombuffer(b,'>f4',nc*4,o+32*nb).reshape(-1,4)[:,:3].astype(float)
    attr=np.frombuffer(b,'>u4',8*g,o+32*nb+16*nc).reshape(-1,8)
    return v[idx[:,:3]],idx[:,3],attr
def vertical(mesh,x,z):
    a,b,c=mesh.transpose(1,0,2)
    b=b-a;c=c-a
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/det
        v=((z-a[:,2])*b[:,0]-(x-a[:,0])*b[:,2])/det
        y=a[:,1]+u*b[:,1]+v*c[:,1]
        return y[(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(abs(det)>1e-6)]

def floor(a,p):
    x,y,z=p
    hits=vertical(geom(a)[0],x,z)
    if not hits.size: raise ValueError((a,p))
    return float(min(hits,key=lambda h:abs(y-h)))
# Internal Wii U slots are in scenery archive order. The western half
# of the player map uses a different numbering.
DISPLAY=[0,1,2,3,4,5,8,9,10,7,11,6]
def original_paths(elf):
    seen=set()
    for a,d,v,f,p,r,h,to,yaw in routes(elf):
        if (a,d) in seen:
            assert (a,d)==(10,9)
            continue
        seen.add((a,d))
        # Retain the upper exit at the stacked landing in displayed area 7.
        # In displayed area 10 the original sand fall is an event, with
        # the cylinder wholly below the solid mesh. Catch its inner rim
        # and leave a clear strip at the returning hunter's landing.
        if (a,d)==(10,9):to=(-1830.,300.,1750.)
        if (a,d)==(8,10):p,r,h=(-8950.,-2350.,-1830.),640.,2520.
        yield a,d,p,r,h,(to[0],floor(d,to)+5,to[2]),yaw
def centers(elf):
    return [(x,z) for x,z in (struct.unpack_from('>ff',elf,0xfab038+24*i) for i in range(12))]
def references(elf):
    refs=[]
    for a in range(12):
        pts=[p for _,d,_,_,_,p,_ in paths(elf) if d==a]
        x,y,z=np.mean(pts,axis=0)
        if a==0:x,y,z=struct.unpack_from('>3f',elf,0xe0b090)
        refs.append((x,floor(a,(x,y,z))+5,z))
    return refs

def paths(elf):
    edges=list(original_paths(elf))
    back={(d,u):np.asarray(to) for u,d,p,r,h,to,yaw in edges}
    for u,d,p,r,h,to,yaw in edges:
        # Drop-offs and the two-level ruined wall do not have matched
        # approach/return coordinates. Place the entrances on the near lip.
        if (u,d)==(0,9):
            p,r=(-2150.,20.,975.),790.
        elif (u,d)==(10,8):
            p,r=(-5250.,-150.,-1170.),1120.
        elif (u,d)==(9,10):
            p,r=(-2200.,-115.,1740.),1050.
        else:
            # Follow the original throat axis outward from the reverse
            # landing. Bias toward the walkable side of the old apron.
            spawn=back[u,d]
            axis=np.array(p)-spawn
            axis[1]=0
            axis/=np.linalg.norm(axis)
            gap=350.
            r=min(1250.,max(720.,r*.30))
            if (u,d)==(4,3):r=1600.
            if (u,d)==(8,10):r=640.;gap=315.
            if u==5 and d in (9,11):r=640.;gap=295.
            if (u,d)==(11,5):gap=275.
            if (u,d)==(3,2):r=1120.;gap=320.
            if (u,d)==(3,4):r=1170.;gap=335.
            center=spawn+axis*(r+gap)
            y=floor(u,spawn+axis*(gap+60))
            center[1]=min(spawn[1],y)-140.
            p=tuple(center)
        if (u,d)==(10,9):
            # Spawn on the unobstructed east side of the restored ruin.
            to=(-850.,floor(9,(-850.,15.,1750.))+5.,1750.)
        yield u,d,p,r,1800.,to,yaw
