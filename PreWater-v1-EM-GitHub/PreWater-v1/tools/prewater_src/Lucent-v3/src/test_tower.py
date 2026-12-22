"""Validate converted assets and compare the physical and visible surfaces."""
import struct
import numpy as np
import port, mod, tex, tower, emc, sbc
from port import NX

def visual(rows,camp=False):
    data={(n,t):b for n,t,b in rows}
    total=0
    for n,t,d in rows:
        if t!=tower.MOD:continue
        model=mod.parse(d)
        m=data[n,tower.MRL]
        assert model['version']==212
        _,ver,nm,nt,_,to,mo=struct.unpack_from('<4s6I',m)
        assert ver==34 and nm==len(model['material_names'])
        fog=set()
        for i,name in enumerate(model['material_names']):
            w=struct.unpack_from('<15I',m,mo+60*i)
            assert w[1]==tower.namehash(name) and w[13]+w[2]<=len(m)
            j=struct.unpack_from('<I',m,w[13]+124)[0]-1
            assert 0<=j<nt
            path=m[to+j*76+12:to+j*76+76].split(b'\0')[0].decode().replace('\\','/')
            if 'GSM_HQ' in path:
                fog.add(i)
                if w[12]:assert w[12]==92 and not w[14]%16 and w[14]+92<=len(m)
            image=tex.decode(data[path,tower.TEX])
            assert image[:,:,3].max()>0
        positions=np.frombuffer(model['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
        assert np.isfinite(positions).all()
        for r in model['mesh_list']:
            assert r['visible'] and r['material']<nm and r['stride']==24
            idx=np.frombuffer(model['ib'],'<u2',r['numIndices']+1,2*r['indexStart']).reshape(-1,4)
            assert (idx[:,3]==65535).all()
            tri=idx[:,:3]
            assert tri.min()>=r['minV'] and tri.max()<=r['maxV']
            assert r['minV']==r['vertexStart'] and r['maxV']<len(positions)
            total+=len(tri)
            if r['material'] in fog:assert r['alpha']==6
            elif camp or n.endswith('m18a01d'):yield positions[tri].astype(float)
    assert total==(14799 if camp else 20689),total
    print('Verified',total,'triangles, material references and texture decoding.')

def vertical(mesh,x,z):
    a,b,c=mesh.transpose(1,0,2)
    b=b-a;c=c-a
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/det
        v=((z-a[:,2])*b[:,0]-(x-a[:,0])*b[:,2])/det
        y=a[:,1]+u*b[:,1]+v*c[:,1]
        return y[(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(abs(det)>1e-6)]

def walls(mesh,alt):
    # Check each ray against wall triangles sliced at the requested height.
    angles=np.linspace(.0001,np.pi*2+.0001,720,endpoint=False)
    dx,dz=np.cos(angles),np.sin(angles)
    best=np.full(len(dx),np.inf)
    for triangle in mesh:
        pts=[]
        for a,b in zip(triangle,np.roll(triangle,1,axis=0)):
            if (a[1]<=alt)==(b[1]<=alt):continue
            pts.append(a+(b-a)*(alt-a[1])/(b[1]-a[1]))
        if not pts:continue
        a,b=pts
        ax,_,az=a;bx,_,bz=b
        with np.errstate(divide='ignore',invalid='ignore'):
            t=(ax*bz-az*bx)/(dx*(bz-az)-dz*(bx-ax))
            hit=((dx*az-dz*ax)*(dx*bz-dz*bx)<=0)&(t>0)
            best[hit]=np.minimum(t[hit],best[hit])
    return best

def check(read):
    scene=list(port.arc(read(tower.STAGE+'a01.arc')))
    surface=np.concatenate(list(visual(scene)))
    common=list(port.arc(read(tower.COMMON)))
    def col(suffix):
        d=next(d for n,t,d in common if n.endswith('m18a01d-a-'+suffix))
        s=sbc.parse(d)
        assert s['gridmem']==sbc.grid_mem(s)
        assert sbc.build_aabbs(s)==s['aabb']
        assert sbc.write_gu(s)==d
        v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
        idx=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:s['parts'][0]['pairs'][3],6:9]
        return v[idx].astype(float)
    floor=col('g00')
    wall=col('w00')
    assert np.array_equal(floor,col('g00-shell')) and np.array_equal(wall,col('w00-shell'))
    assert len(floor)==1595 and len(wall)==159
    info=next(d for n,t,d in common if n.endswith('m18a01d-info'))
    q=list(port.arc(read(NX+'loc/arc/quest/q0011369.arc')))
    boss=next(d for n,t,d in q if n.endswith('b_m18em037_69'))
    radii=walls(wall,120)
    print('Perimeter misses',np.isinf(radii).sum(),'radii',radii.min(),radii.max())
    assert np.isfinite(radii).all()
    for x,y,z in (struct.unpack_from('<3f',info,40),struct.unpack_from('<3f',boss,20)):
        a,b=vertical(floor,x,z),vertical(surface,x,z)
        assert len(a) and len(b)
        print('Spawn',round(x),round(z),'ground',a.round(2),'mesh',b.round(2))
        assert np.min(abs(a-y))<10 and np.min(abs(b-y))<30
        assert radii[round(np.arctan2(z,x)*360/np.pi)%720]>np.hypot(x,z)+250
    errors=[]
    for i in range(0,len(radii),10):
        for k in (.15,.45,.65,.85):
            a=i*np.pi/360;x,z=k*radii[i]*np.cos(a),k*radii[i]*np.sin(a)
            ground=vertical(floor,x,z)
            draw=vertical(surface,x,z)
            assert len(ground) and len(draw),(x,z)
            errors.append(np.min(abs(ground[:,None]-draw[None,:])))
    print(len(errors),'surface checks, height delta median / 95th / max',np.percentile(errors,[50,95,100]))
    assert np.percentile(errors,95)<25
    print('Collision, projectile geometry and both spawns verified.')
