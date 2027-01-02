from build import *
from functools import lru_cache
CAFE=Path('scratch/3u')
ELF=Path('scratch/3u.elf')
@lru_cache(None)
def stage(a=None):
    return list(cafe_arc(CAFE/('arc/stage/m05/m05'+('' if a is None else f'a{a:02}')+'.arc')))

DISPLAY=[0,2,1,3,5,6,4,7,8,10,9]
COUNT=11
def centers(elf):
    return [struct.unpack_from('>2f',elf,0xfb0714+24*i) for i in range(COUNT)]
def routes(elf):
    for a in range(COUNT):
        o=struct.unpack_from('>I',elf,0xfb0690+a*4)[0]-0x10000000+0xde4360
        while elf[o]!=255:
            dest,var,flag,x,y,z,r,h,_,_,_,tx,ty,tz,yaw=struct.unpack_from('>BBH11fI',elf,o)
            yield a,dest,var,flag,(x,y,z),r,h,(tx,ty,tz),yaw
            o+=52
def sb(a,wall=False):
    return next(b for n,t,b in stage() if n.endswith(f'm05a{a:02}d-a-'+('w00' if wall else 'g00')))
@lru_cache(None)
def geom(a,wall=False):
    b=sb(a,wall)
    p,g,na,nb,nc=struct.unpack_from('>HHIII',b,16)
    o=0xa4+80*(p-1)+28*na+176
    idx=np.frombuffer(b,'>u2',nb*16,o).reshape(-1,16)[:,6:10].astype(int)
    v=np.frombuffer(b,'>f4',nc*4,o+32*nb).reshape(-1,4)[:,:3].astype(float)

    for j in range(p):
        begin,count=struct.unpack_from('>IH',b,84+80*j+52)
        vo,nv=struct.unpack_from('>IH',b,84+80*j+60)
        selection=idx[begin:begin+count,:3]
        assert selection.max()<nv
        selection+=vo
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
    t,ix,attr=geom(a)
    if a==6: # suimen is a contact plane above the floor, not solid ground
        wet=(attr[ix,1]==4)
        assert set(ix[wet])=={8}
        t=t[~wet]
    hits=vertical(t,x,z)
    if not hits.size: raise ValueError((a,p))
    return float(min(hits,key=lambda h:abs(y-h)))

# Unlike a regular gate these have no reverse landing on the same level.
# Target the lower mining shelf in area 9 and the east rim in area 10.
DROPS={(9,4,0):((1780,0,100),(3050,-235,100),680.),
       (10,8,1):((1480,-6100,-2720),(2390,-6320,-2720),630.)}
def paths(elf):
    src=list(routes(elf));back={};counts={}
    for u,d,var,fl,p,r,h,to,yaw in src:back.setdefault((d,u),np.array(to))
    for u,d,var,fl,p,r,h,to,yaw in src:
        no=counts.get((u,d),0);counts[u,d]=no+1
        x,y,z=back[d,u]
        to=(x,floor(d,(x,y,z))+5,z)
        if (u,d)==(3,4):
            # MH3U's upper ledge cylinder. The first shelf is below its base.
            yield u,d,p,r,h,to,yaw
            continue
        if (u,d,no) in DROPS:
            start,p,r=DROPS[u,d,no]
        else:
            spawn=back[u,d].copy()
            spawn[1]=floor(u,spawn)+5.
            axis=np.array(p)-spawn;axis[1]=0.
            axis/=np.linalg.norm(axis)
            gap=315. if (u,d) in ((0,1),(3,4),(4,7),(7,8),(9,10),(10,9)) else 340.
            angle=np.deg2rad({(0,1):8,(4,7):8,(9,10):-16,(10,9):-8}.get((u,d),0))
            axis=axis*np.cos(angle)+np.array([-axis[2],0,axis[0]])*np.sin(angle)
            r=min(1100.,max(600.,r*.30))
            center=spawn+axis*(r+gap)
            center[1]=spawn[1]-220.
            p=tuple(center)
            # Keep the adjacent ore and random node outside the narrow gates.
            if (u,d)==(10,9):p=tuple(spawn+[-348.,-160.,-401.]);r=185.
        yield u,d,p,r,1800.,to,yaw

def references(elf):
    refs=[]
    for a in range(COUNT):
        pts=[p for _,d,_,_,_,p,_ in paths(elf) if d==a]
        x,y,z=pts[0] if a else (-590.,0.,100.)
        refs.append((x,floor(a,(x,y,z))+5,z))
    return refs
