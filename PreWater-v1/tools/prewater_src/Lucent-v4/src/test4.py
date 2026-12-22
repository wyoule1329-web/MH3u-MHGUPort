"""Read back the overlay. Only four asset archives are allowed to change."""
import numpy as np
import struct
import repair as r
import test_tower as geo
import sbc,tex,mod
from port import arc
from tower import MOD,MRL,TEX
def rows(read,key):return {(n,t):d for n,t,d in arc(read(key))}
def diff(read,old,key):
    a,b=rows(read,key),rows(old,key)
    assert list(a)==list(b)
    return {k[0].split('/')[-1] for k in a if a[k]!=b[k]}

def tail(read,old):
    assert diff(read,old,r.EM)=={'em037_00_BM'}
    def bm(fn):return next(d for n,t,d in arc(fn(r.EM)) if n.endswith('/mod/em037_00_BM'))
    a,b=bm(read),bm(old)
    assert len(a)==len(b) and a[:56]==b[:56]
    new,original=tex.decode(a),tex.decode(b)
    outside=np.ones(new.shape[:2],bool)
    outside[680:844,564:968]=False
    assert np.array_equal(new[outside],original[outside])
    assert np.array_equal(new[:,:,3],original[:,:,3])
    g=mod.parse(next(d for n,t,d in arc(read(r.EM)) if t==MOD and n.endswith('/mod/em037_00')))
    x=next(x for x in g['mesh_list'] if x['group']==16 and x['stride']==36)
    off=x['streamOff']+36*x['vertexStart']
    vertices=np.frombuffer(g['vb'],'u1',36*x['numVertices'],off).reshape(-1,36)
    uv=vertices[:,20:24].copy().view('<f2').astype(float)
    idx=np.frombuffer(g['ib'],'<u2',x['numIndices'],2*x['indexStart']).astype(int)-x['vertexStart']
    tri=np.lib.stride_tricks.sliding_window_view(idx,3)
    tri=tri[(tri<len(uv)).all(1)]
    assert len(tri)>6 and tri.min()>=0
    corners=uv[tri]
    v=corners[:,1:]-corners[:,:1]
    corners=corners[abs(np.linalg.det(v))>1e-8]
    sample=np.concatenate([q[0]*i/10+q[1]*j/10+q[2]*(10-i-j)/10 for q in corners
        for i in range(11) for j in range(11-i)],axis=0).reshape(-1,2)
    for k in range(5):
        def luminance(data):
            img=tex.decode(data,k)
            x,y=(sample*img.shape[0]).astype(int).T
            return img[y,x,:3].mean(1)
        before=luminance(b)
        after=luminance(a)
        assert np.mean(after)>55 and (after<8).mean()<.02
        print('Tail group 16, mip',k,'sampled brightness',round(before.mean(),2),'to',round(after.mean(),2))
    print(len(sample),'UV samples per mip. Cloak, combat, carves, detached tail, wound and original alpha unchanged.')

def camp(read,old):
    assert diff(read,old,r.COMMON)=={'m18a00d-info','m18a00d-a-w00','m18a00d-a-w00-shell'}
    area=list(arc(read(r.CAMP)))
    surfaces=np.concatenate(list(geo.visual(area,True)))
    common=list(arc(read(r.COMMON)))
    def data(key):return next(b for n,t,b in common if n.endswith('m18a00d-'+key))
    def collision(key):
        b=data('a-'+key)
        s=sbc.parse(b)
        assert s['gridmem']==sbc.grid_mem(s) and sbc.write_gu(s)==b and sbc.build_aabbs(s)==s['aabb']
        for i,g in enumerate(s['grids']):
            assert g['raw']==sbc.build_grid(s,i,g['nx'],g['nz'])['raw']
        v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
        idx=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9]
        return v[idx].astype(float)
    wall=collision('w00')
    ground=collision('g00')
    assert np.array_equal(wall,collision('w00-shell')) and np.array_equal(ground,collision('g00-shell'))
    assert len(wall)==450 and len(ground)==852
    info=data('info')
    assert len(info)==172 and struct.unpack_from('<I',info,24)[0]==3
    bed,blue,red=[struct.unpack_from('<3fHHff',info,32+28*j) for j in range(3)]
    assert [x[3] for x in (bed,blue,red)]==[0,1,2]
    assert info[133]==1 and info[165]==255
    spawn=np.array(struct.unpack_from('<3f',info,152))
    exit=np.array(struct.unpack_from('<3f',info,120))
    radius=struct.unpack_from('<f',info,136)[0]
    # Check actual vertices near the trigger positions.
    obj=mod.parse(next(b for n,t,b in area if t==MOD))
    vert=np.frombuffer(obj['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
    m=next(m for m in obj['mesh_list'] if obj['material_names'][m['material']]=='XfB_TowerCamp00')
    crates=vert[m['minV']:m['maxV']+1]
    for record in (blue,red):
        center=np.array(record[:3])
        pts=crates[np.linalg.norm((crates-center)[:,[0,2]],axis=1)<150]
        assert len(pts)>100 and np.linalg.norm((pts.mean(0)-center)[[0,2]])<45
        assert pts[:,1].min()<=1 and pts[:,1].max()>=150
    gaps=[]
    for rec in [bed,blue,red,(exit[0],exit[1],exit[2],-1,None,radius)]:
        point=np.array(rec[:3])
        dest=point.copy()
        dest[1]=6
        if rec[3]!=-1:
            dest[2]+=150
            assert np.linalg.norm(point-dest)<rec[5]
        for s in np.linspace(0,1,41):
            x,y,z=spawn*(1-s)+dest*s
            g=geo.vertical(ground,x,z)
            v=geo.vertical(surfaces,x,z)
            assert len(g) and len(v) and abs(g.max()-y)<65
            gaps.append(np.min(abs(v-g.max())))
        dx,dy,dz=dest-spawn
        pos=round(np.arctan2(dz,dx)*360/np.pi)%720
        dist=geo.walls(wall-spawn,110)[pos]
        assert dist>np.hypot(dx,dz)-(radius if rec[3]==-1 else 0),(rec[3],dist,np.hypot(dx,dz))
    print('Camp bed, supply, delivery and arena paths clear.',len(gaps),'sampled heights, maximum error',round(max(gaps),2))
    assert max(gaps)<35

def weather(read):
    for key in (r.CAMP,r.ARENA):
        entries=list(arc(read(key)))
        sky=next(d for n,t,d in entries if n.endswith('TowerNight_BM'))
        assert tex.decode(sky)[:,:,3].min()==255
        assert not any('yozora' in n or 'moon0' in n for n,t,d in entries)
        count=mist=animated=0
        for name,t,b in entries:
            if t!=MOD:continue
            obj=mod.parse(b)
            lib=next(d for k,kind,d in entries if k==name and kind==MRL)
            mo=struct.unpack_from('<I',lib,24)[0]
            v=np.frombuffer(obj['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
            for m in obj['mesh_list']:
                mat=obj['material_names'][m['material']]
                w=struct.unpack_from('<15I',lib,mo+60*m['material'])
                slot=struct.unpack_from('<I',lib,w[13]+124)[0]
                path=lib[28+76*(slot-1)+12:][:64].split(b'\0')[0]
                if mat=='XfB_TowerNight':
                    count+=1
                    assert m['alpha']==0 and w[3]==0x62b2d186
                    idx=np.frombuffer(obj['ib'],'<u2',m['numIndices']+1,2*m['indexStart']).reshape(-1,4)[:,:3]
                    p=v[idx].astype(float)
                    dot=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,0])
                    assert np.all(dot<0)
                    assert np.allclose(np.linalg.norm(p,axis=2),18600)
                if b'kiri' in path and b'GSM' in path:
                    mist+=1
                    assert w[3]==0x23baf188 and w[4]==0x7d2f61bb
                    if w[12]:
                        o=w[14]
                        assert o%16==0 and struct.unpack_from('<I',lib,o+8)==struct.unpack_from('<I',lib,o+68)
                        animated+=1
                if mat=='XfBAW_TowerLowMist':
                    p=v[m['minV']:m['maxV']+1]
                    assert 30<p[:,1].min()<40 and 60<p[:,1].max()<70
                    assert w[12]==92 and m['alpha']==6
        assert count==1
        if key==r.ARENA:
            assert mist==33 and animated>15,(mist,animated)
            a=tex.decode(next(d for n,t,d in entries if 'kiri02_GSM' in n))
            assert np.ptp(a[:,:,3])>70
            print('One inward opaque dome per area. Mist mesh count',mist,'animated',animated,'ground mask alpha range',a[:,:,3].min(),a[:,:,3].max())
def run(read,old):
    tail(read,old)
    camp(read,old)
    weather(read)
    geo.check(read)
