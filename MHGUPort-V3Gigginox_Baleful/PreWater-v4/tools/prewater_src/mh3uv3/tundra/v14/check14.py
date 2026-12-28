"""Read back the ZIP. Check layer changes, climbing geometry and all v13 routes."""
from build14 import *
from build13 import geometry,collision,planes,get_map,clearance,inside,floor,entries
from surface14 import MOD,MRL,TEX,readmodel,tex
from exits14 import exit_checks
from traverse import Area
from scipy.ndimage import distance_transform_edt
from struct import iter_unpack
import numpy as np
import sbc

def parsed(r):
    return readmodel(*(next(d for n,k,d in r if k==t)for t in (MOD,MRL)))
def compare_graphics(i,a,b):
    before,after=parsed(a),parsed(b)
    assert before['material_names']==after['material_names']
    assert before['meshes']==after['meshes'] and max(after['vertices'],after['indices'])<65535
    assert after['edges']==sum(len(h['tri']) for h in after['mesh_list'])
    changed=0;vert=0
    lib=next(d for n,k,d in b if k==MRL)
    for j,(h,k)in enumerate(zip(before['mesh_list'],after['mesh_list'],strict=True)):
        assert h['tex']==k['tex'] and h['material']==k['material']
        assert np.isfinite(k['pos']).all() and np.isfinite(k['uv']).all()
        if i==8 and j==41:
            assert k['tex']=='hone' and k['mat'][3]==0x23baf188
            assert k['mat'][4]==0x7d2f61bb and k['mat'][7]==0x8f980000
            def area(h):
                x=h['pos'][h['tri']].astype(float)
                n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])[:,1]
                assert np.min(n)>0
                return .5*n.sum()
            ratio=area(k)/area(h)
            assert .37<ratio<.44
            def pixels(rs):
                tx=next(d for n,t,d in rs if n.endswith('hone_BM'))
                assert tex.reencode_gu_container(tx)==tx
                return tex.decode_gu(tex.parse(tx))
            old=pixels(a);new=pixels(b)
            assert np.mean((new[:,:,3]>=128)==(old[:,:,3]>=128))>.999
            print('PASS   Area 8 bone outlines cover %.1f%% of the old rectangular footprint. Winding, texture alpha and mip layout checked.'%(100*ratio))
            continue
        assert np.array_equal(h['ids'],k['ids'])
        if j not in FIELDS[i]:
            assert np.array_equal(h['v'],k['v'])
            continue
        assert np.array_equal(h['pos'][:,::2],k['pos'][:,::2])
        assert np.array_equal(h['v'][:,23],k['v'][:,23])
        dy=k['pos'][:,1]-h['pos'][:,1]
        assert dy.min()>=0 and dy.max()<=1.651
        vert+=int((dy>0).sum())
        assert u('<f',lib,k['mat'][13]+364)[0]==1
        changed+=1
    print('PASS   Area %d. %d terrain layers checked, %d vertices lifted. Ground positions in X/Z and vertex opacity preserved.'%(i,changed,vert))

def wall(archive):
    ar=rows(archive)
    def get(i):return next(d for n,t,d in ar if n.endswith('a%02dd-a-w00'%i))
    d=get(7)
    s=sbc.parse(d)
    assert s['gridmem']==sbc.grid_mem(s) and sbc.write_gu(s)==d and s['aabb']==sbc.build_aabbs(s)
    grid=s['grids'][0]
    assert grid['raw']==sbc.build_grid(s,0,grid['nx'],grid['nz'])['raw']
    ts=geometry(d)
    ids=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,9]
    seen=[]
    for a,b,order,k in iter_unpack('<HH4sH',s['polys']):
        for ix in ([a,b]if b!=65535 else[a]):
            assert ids[ix]==k
            seen.append(ix)
    assert sorted(seen)==list(range(len(ts)))
    groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    ref=np.frombuffer(sbc.parse(get(0))['groups'],'<u4').reshape(-1,8)
    assert np.array_equal(groups[[7,1,11]],ref[[4,1,8]])
    face=ts[ids==7];lip=ts[ids==11]
    assert face.shape==lip.shape==(2,3,3) and np.allclose(lip[:,:,::2],face[:,:,::2])
    assert lip[:,:,1].min()==face[:,:,1].max()==500 and lip[:,:,1].max()==700
    a,b=face[0,1:];p=(a+b)/2;p[1]=0
    side=b-a;side/=np.linalg.norm(side)
    f=np.array([-side[2],0,side[0]])
    normals=np.frombuffer(s['tris'],'<f4').reshape(-1,8)[:,:3]
    assert np.all(normals[ids==7]@f<-.999) and np.all(normals[ids==11]@f>.999)
    print('PASS   Area 7 contact surface, side stops and upper lip match the camp climb types. Wall data, face references, bounds and spatial grid rebuilt.')
    return p,side,f
def climb(archive):
    p,side,f=wall(archive)
    geo=collision(entries(archive));_,ex,land=planes(archive)
    g=geo[7,'g'];w=geo[7,'w']
    # Sweep each lane at standing height before contact and after cresting.
    for x in (-85.,-42.,0.,42.,85.):
        for high,inset in [(False,-1),(True,1)]:
            ly=500 if high else 10
            for d in np.arange(85,600,10):
                q=p+x*side+f*inset*d;q[1]=ly
                q[1]=floor(g,q)
                assert abs(q[1]-ly)<12 and abs(q[1]-(500 if high else 10))<40
                assert clearance(w,q)>74,(x,d,q,clearance(w,q))
                assert not any(inside(q,e)for (i,j),e in ex.items()if i==7)
                ly=q[1]
    print('PASS   Five lanes reach the climb and clear the lip on the upper floor. The wall is about 490 units high above the approach.')
    for step,margin in [(30,95.),(20,80.)]:
        low=Area(geo,7,{**land,(10,7):(4100.,10.,0.,0)},step,margin)
        safe=low.safe&~np.logical_or.reduce(list(low.masks(ex).values()))
        lbl=low.region(safe)
        foot=p-f*170+[0,10,0]
        ix=low.nearest(lbl,foot)
        assert ix>=0 and set(i for i,j in land if j==7)=={4,5}
        for i in (4,5):assert low.nearest(lbl,land[i,7])==ix
        # Set grid extents and prefer the upper sheet where floors overlap.
        high=Area(geo,7,{(0,7):(-1500.,500.,-600.,0),(1,7):(4000.,500.,5000.,0)},step,margin)
        ok=high.safe&(high.y>400)&(high.y<700)
        hl=high.region(ok)
        top=p+f*170+[0,500,0]
        it=high.nearest(hl,top)
        assert it>=0 and (hl==it).sum()*step**2>1.3e7
        rad=distance_transform_edt(hl==it)*step
        assert rad.max()>1200
        for d in (250,800,1500,2200,3000):
            assert high.nearest(hl,p+f*d+[0,500,0])==it
        print('PASS   Grid %d. Both entrances (4 and 5) reach the foot. Connected upper ground includes a clear radius of %d map units.'%(step,rad.max()))
    return low,(lbl==ix),high,(hl==it),p,f,land

def verify(prev,base,patch,prior):
    if not __debug__:raise RuntimeError('Enable assertions')
    with ZipFile(patch)as z:assert z.namelist()==list(HASH) and z.testzip() is None
    for k in HASH:
        old=original(prev,base,k);new=load(patch,k)
        assert modify(old,k)==new
        a,b=rows(old),rows(new)
        changed=[]
        for j,(x,y)in enumerate(zip(a,b,strict=True)):
            assert x[:2]==y[:2]
            if x[2]!=y[2]:changed.append(y[:2])
            else:
                def member(d):
                    n,_,o=u('<III',d,80+j*80)
                    return d[o:o+n]
                assert member(old)==member(new)
        if k==MAP:
            assert len(changed)==1 and changed[0][0].endswith('a07d-a-w00')
            assert planes(old)==planes(new)
            print('PASS   Only the Area 7 hunter wall changed in m38.arc. All 28 exit volumes, arrivals, camera, projectiles, floors and navigation resources are unchanged.')
            climb(new)
        else:
            i=int(k[-6:-4])
            assert sorted(t for n,t in changed)==sorted([MOD,MRL]+([TEX]if i==8 else []))
            compare_graphics(i,a,b)
    print('PASS   All five archives rebuild exactly. ZIP contents and every compressed member outside the edit list verified.')
    exit_checks(load(patch,MAP),get_map(prior))
if __name__=='__main__':verify(*sys.argv[1:])
