"""Asset-only v4 fixes. Requires the complete, verified v3 ZIP."""
import struct
import numpy as np
from build import encode,pack,cafe_arc,cafe_tex
from port import arc,NX
import tower,tex,mod,sbc
from tower import MOD,MRL,TEX,namehash
EM=NX+'arc/enemy/em037_02.arc'
CAMP=tower.STAGE+'a00.arc'
ARENA=tower.STAGE+'a01.arc'
COMMON=tower.COMMON
DONOR=NX+'arc/stage/m32d/a00.arc'
POINTS=NX+'loc/arc/stage/map_com/m32.arc'
BOX=np.array([[-1450.,1.,-450.],[-1920.,1.,-450.]])
TENT=np.array([-1760.,-499.,-90.],np.float32)
def tail(v3,gu):
    # GU group 16 uses an alternate UV island absent from the Cafe atlas.
    # Copy GU's corresponding worn scales, tinted from the matching group 15
    # region. Retain the GU alpha channel, detached model and wound patch.
    out=[]
    src=(gu/'arc/enemy/em037_00.arc').read_bytes()
    for n,t,d in arc(v3):
        if n.endswith('/mod/em037_00_BM'):
            stock=tex.decode(next(b for k,r,b in arc(src) if k==n and r==t))
            a=tex.decode(d).copy()
            assert a.shape==stock.shape==(1024,1024,4)
            scale=a[:58,674:910,:3].mean((0,1))/stock[:58,674:910,:3].mean((0,1))
            assert np.all((scale>1)&(scale<1.4))
            rect=np.s_[683:844,564:966,:3]
            assert a[700:810,668:942,:3].mean()<1
            patch=stock[rect].astype(float)*scale
            a[rect]=np.clip(patch,0,255)
            # Retain original top-level BC blocks outside the repaired island.
            # Refilter lower mip levels from the corrected atlas.
            rep=encode(d,a)
            hdr=tex.parse(d)
            fmt=tex.FMT_GU[hdr['fmt']]
            w,h,bpp,bh,off,size=tex.gu_layout(1024,1024,hdr['mips'],fmt)[0]
            start=len(d)-len(hdr['data'])
            assert off==0 and fmt in ('bc1','bc3')
            old=tex.deswizzle(hdr['data'][:size],w,h,bpp,bh).copy()
            new=tex.deswizzle(rep[start:start+size],w,h,bpp,bh)
            old[170:211,141:242]=new[170:211,141:242]
            d=d[:start]+tex.swizzle(old,bpp,bh)+rep[start+size:]
        out.append((n,t,d))
    return pack(out)

def camp_props(read):
    # The supplied GU Tower camp in map 32 has the tent, two chests,
    # pennant and bed with three matching area-info records.
    entries=list(arc(read(DONOR)))
    model=mod.parse(next(d for n,t,d in entries if t==MOD and n.endswith('m05a00d')))
    m=next(d for n,t,d in entries if t==MRL and n.endswith('m05a00d'))
    _,_,nm,nt,_,to,mo=struct.unpack_from('<4s6I',m)
    refs={}
    for i in range(nm):
        w=struct.unpack_from('<15I',m,mo+60*i)
        slot=struct.unpack_from('<I',m,w[13]+124)[0]
        if 0<slot<=nt:
            refs[w[1]]=m[to+76*(slot-1)+12:][:64].split(b'\0')[0].decode().replace('\\','/')
    rows=[];textures={}
    for i in (0,1,2,3,4,5,7,8,9,10,11,12,14,15):
        x=model['mesh_list'][i]
        assert x['fmt']==0x207d603b and x['stride']==24 and not x['binflip']
        nm=model['material_names'][x['material']]
        path=refs[namehash(nm)]
        target='stage/m39d/camp/'+path.split('/')[-1]
        textures[target]=next(b for k,t,b in entries if t==TEX and k==path)
        start=x['vertexStart']
        v=np.frombuffer(model['vb'],'u1',x['numVertices']*24,x['streamOff']+24*start).reshape(-1,24)
        p=v[:,:12].copy().view('<f4')
        uv=v[:,16:20].copy().view('<f2').astype(float)
        uv[:,1]=1-uv[:,1]
        c=v[:,20:].copy()
        c[:,:3]=np.clip(c[:,:3]*[.95,1.05,1.23]+[4,6,8],0,145)
        if not x['alpha']:c[:,3]=255
        q=v[:,12:16].copy().view('<u4').ravel()
        nor=np.stack([(q>>offset)&1023 for offset in (0,10,20)],1).astype(float)/511.5-1
        idx=np.frombuffer(model['ib'],'<u2',x['numIndices'],2*x['indexStart']).astype(int)
        assert 65535 not in idx
        tri=np.lib.stride_tricks.sliding_window_view(idx-start,3).copy()
        tri[1::2]=tri[1::2,::-1]
        tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2])]
        assert tri.min()>=0 and tri.max()<len(p)
        if i==0:
            blue=p[:,0]>0
            assert np.all(np.ptp(blue[tri].astype(int),1)==0)
            for hit,anchor,where in [(blue,[635,500,1095],BOX[0]),(~blue,[-505,500,-425],BOX[1])]:
                # Both chest openings face the approach from the center.
                angle=np.radians(-165. if hit is blue else -60.)
                a,b=np.cos(angle),np.sin(angle)
                rot=np.array([[a,0,-b],[0,1,0],[b,0,a]])
                p[hit]=(p[hit]-anchor)@rot+where
                nor[hit]=nor[hit]@rot
        else:p+=TENT
        rows.append((False,'XfB_TowerCamp%02d'%i,target,bool(x['alpha']),p,nor,uv,c,tri.ravel()))
    return rows,textures

def sky_texture(src):
    # Continuous equirectangular projection with a wrap-safe cloud band and
    # the Cafe moon at its original azimuth and elevation. Opaque everywhere.
    bm={n.split('-')[-1]:cafe_tex(b) for n,t,b in src if t==TEX and ('-yozora' in n or '-moon' in n)}
    stars=bm['yozora01_BM']
    cloud=bm['yozora09_BM']
    milky=bm['yozora06_BM']
    moon=bm['moon01_BM']
    w,h=2048,1024
    out=np.empty((h,w,4),np.uint8)
    x=(np.arange(w,dtype=np.float32)+.5)/w
    a=(x-.5)*2*np.pi
    for start in range(0,h,64):
        y=(np.arange(start,start+64,dtype=np.float32)[:,None]+.5)/h
        alt=(.5-y)*np.pi
        elev=np.cos(alt)
        # Direction sampling avoids seams at poles and the rear meridian.
        def sample(im,u,v):
            ix=np.floor(im.shape[1]*u).astype(int)%im.shape[1]
            iy=np.floor(im.shape[0]*v).astype(int)%im.shape[0]
            return im[iy,ix,:3].astype(np.float32)
        star=sample(stars,x*4,y*2)
        sky=star*[.77,.81,.91]+[3,7,17]
        gas=sample(cloud,x*3+.04*np.cos(alt*4),y*2.5+.12*np.sin(a*2))
        dust=sample(milky,x*2+.11*np.cos(alt*4),y*2+.06*np.sin(a))
        sky+=gas*[.075,.108,.157]+dust*[.038,.05,.075]
        sky=sky*np.minimum(1,elev*6)[:,:,None]+np.maximum(0,1-elev*6)[:,:,None]*[7,14,31]
        horizon=np.exp(-((alt-.004)/.18)**2)[:,:,None]
        sky=sky*(1-.40*horizon)+horizon*[25,46,82]
        r=np.hypot((a-.00018)*.995,alt-.100)
        sky+=np.exp(-((r/.119)**2))[:,:,None]*[45,60,85]
        sky+=np.exp(-((r/.32)**2))[:,:,None]*[10,20,34]
        mx=((a-.00018)/.119+.5)*128
        my=((.1-alt)/.119+.5)*128
        inside=(mx>=0)&(mx<128)&(my>=0)&(my<128)
        pixel=moon[np.clip(my,0,127).astype(int),np.clip(mx,0,127).astype(int)]
        weight=(pixel[:,:,3]*inside/255.)[:,:,None]
        sky=sky*(1-weight)+pixel[:,:,:3]*[1.39,1.49,1.61]*weight
        out[start:start+64,:,:3]=np.clip(sky,0,255)
    out[:,:,3]=255
    out[:,0]=out[:,-1]=np.rint((out[:,0].astype(float)+out[:,-1])/2)
    return tex.encode_gu(out,'bc1')

def dome():
    w,h=96,48
    u,v=np.meshgrid(np.linspace(0,1,w+1),np.linspace(0,1,h+1))
    a=(u-.5)*2*np.pi
    b=(.5-v)*np.pi
    direction=np.stack([np.sin(a)*np.cos(b),np.sin(b),-np.cos(a)*np.cos(b)],-1).reshape(-1,3)
    p=(direction*18600).astype('<f4')
    uv=np.stack([u,1-v],-1).reshape(-1,2)
    c=np.full((len(p),4),127,'u1')
    c[:,3]=255
    tri=[]
    for j in range(h):
        for i in range(w):
            k=(w+1)*j+i
            if j:tri.append((k,k+w+1,k+1))
            if j<h-1:tri.append((k+1,k+w+1,k+w+2))
    tri=np.array(tri)
    q=p[tri]
    if np.cross(q[0,1]-q[0,0],q[0,2]-q[0,0])@q[0,0]>0:tri=tri[:,::-1]
    return True,'XfB_TowerNight','stage/m39d/sky/TowerNight_BM',False,p,-direction,uv,c,tri.ravel()

def mist_layer():
    # A second, low scroll of the original ground noise catches light at
    # ankle height. Continuous, feathered edges outside the playable floor.
    x,z=np.meshgrid(np.linspace(-7600,7600,65),np.linspace(-5400,5400,49))
    y=49+9*np.sin(x/710+z/420)+8*np.cos(z/480)
    p=np.stack([x,y,z],-1).reshape(-1,3).astype('<f4')
    uv=np.stack([x/2030+.33,z/1840-.27],-1).reshape(-1,2)
    nor=np.tile([0.,1.,0.],(len(p),1))
    c=np.full((len(p),4),126,'u1')
    c[:,3]=(np.clip(np.minimum((7600-abs(x))/1350,(5400-abs(z))/1280),0,1)*139).ravel()
    tri=[]
    for j in range(48):
        for i in range(64):
            k=j*65+i
            tri.extend((k,k+65,k+1,k+1,k+65,k+66))
    return False,'XfBAW_TowerLowMist','stage/m13n/m13a01n/m13a01n-kiri02_GSM_HQ',True,p,nor,uv,c,np.array(tri)

def camp_info(old,donor):
    assert old[:8]==donor[:8]==b'SIS\0\x06\0\0\0'
    assert struct.unpack_from('<I',old,24)[0]==1
    assert struct.unpack_from('<I',donor,24)[0]>=3
    points=bytearray(donor[28:28+3*28])
    for i,where in enumerate([np.array([-970.,518.,-30.])+TENT,*BOX]):
        assert struct.unpack_from('<H',points,28*i+16)[0]==i
        struct.pack_into('<3f',points,28*i+4,*where)
    # Preserve the donor bed angle. The crates keep the donor interaction
    # radius, their facing matches the rotation of each visible model.
    for i,deg in ((1,-165),(2,-60)):
        struct.pack_into('<H',points,i*28+18,round(deg*65536/360)&65535)
    b=bytearray(old[:24])+struct.pack('<I',3)+points+old[56:]
    # Turn the start/cart arrival toward the camp while keeping the v3
    # spawn location and the arena exit exactly in place.
    struct.pack_into('<H',b,110+56,0xba00)
    return bytes(b)

def prop_walls(raw):
    s=sbc.parse(raw)
    assert len(s['parts'])==1
    assert struct.unpack_from('<I',s['groups'],96)[0]==0x02000000
    def quad(a,b,top):
        x,z=a
        x1,z1=b
        vertices=[(x,-40,z),(x1,-40,z1),(x1,top,z1),(x,top,z)]
        off=s['nC']
        s['verts']+=b''.join(struct.pack('<4f',*p,0.) for p in vertices)
        s['nC']+=4
        for tri in [(0,1,2),(0,2,3)]:
            p,q,r=np.array([vertices[j] for j in tri],float)
            n=np.cross(q-p,r-p)
            n/=np.linalg.norm(n)
            s['tris']+=struct.pack('<3f4HI4sI',*n,*(j+off for j in tri),3,0,bytes(4),0)
            s['polys']+=struct.pack('<HH4sH',s['nB'],65535,b'\xff'*4,3)
            s['nA']+=1
            s['nB']+=1
    def rect(x,z,rx,rz,height):
        # Positive z normal for the front of each prop.
        corners=[(x-rx,z+rz),(x+rx,z+rz),(x+rx,z-rz),(x-rx,z-rz)]
        for a,b in zip(corners,corners[1:]+corners[:1]):quad(a,b,height)
    for x,_,z in BOX:rect(x,z,81,68,181)
    # U of thin walls around the back and sides. Keep the full front open.
    rect(-2850,-496,353,35,413)
    rect(-3182,-218,27,258,404)
    rect(-2459,-275,24,210,393)
    p=s['parts'][0]
    p['pairs']=(0,s['nA'],0,s['nB'],0,s['nC'])
    verts=np.frombuffer(s['verts'],'<f4').reshape(-1,4)
    bounds=np.frombuffer(p['bbox'],'<f4').reshape(2,4)
    assert (verts>=bounds[0]).all() and (verts<=bounds[1]).all()
    s['aabb']=sbc.build_aabbs(s)
    g=s['grids'][0]
    s['grids'][0]=sbc.build_grid(s,0,g['nx'],g['nz'])
    return sbc.write_gu(s)

def common(read):
    sis=next(d for n,t,d in arc(read(POINTS)) if 'a00' in n and d[:4]==b'SIS\0')
    out=[]
    for n,t,d in arc(read(COMMON)):
        if n.endswith('m18a00d-info'):d=camp_info(d,sis)
        if n.endswith(('m18a00d-a-w00','m18a00d-a-w00-shell')):d=prop_walls(d)
        out.append((n,t,d))
    return pack(out)

def update(read,gu,cafe):
    sky=sky_texture(list(cafe_arc(cafe/'arc/stage/m25/m25a01.arc')))
    base=tower.STAGE.replace('39d','34d')
    arena=read(base+'a01.arc')
    return {
        CAMP:tower.scene(cafe,read(base+'a00.arc'),arena,read=read,skydata=sky),
        ARENA:tower.scene(cafe,arena,read=read,skydata=sky),
        COMMON:common(read),
        EM:tail(read(EM),gu)
    }
