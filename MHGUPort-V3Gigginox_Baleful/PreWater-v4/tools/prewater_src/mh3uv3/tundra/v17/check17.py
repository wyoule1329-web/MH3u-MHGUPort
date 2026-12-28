"""Validate the three-room v17 overlay against the v16 input."""
import sys
from build17 import original, HASH, edit
from formats import BASE, ZipFile, load, rows, MOD, MRL, readmodel, np, model_bytes

def parse(rr):
    def member(t):
        b, = [x for _,k,x in rr if t==k]
        return b
    data = member(MOD)
    m = readmodel(data,member(MRL))
    assert model_bytes(data,m)==data
    assert max(m['vertices'],m['indices']) < 65535
    assert m['edges']==sum(len(g['tri']) for g in m['mesh_list'])
    return m

def cave(ms):
    # Check all of the flat floor overlays in both batches, independently
    # of the three known corner indices. Test solid support at each center.
    solid = np.vstack([g['pos'][g['tri']] for g in ms
                       if g['visible'] and g['mat'][7]>>24==0x8c])
    a,b,c = solid.astype(float).transpose(1,0,2)
    u,v = b-a,c-a
    det = u[:,0]*v[:,2]-u[:,2]*v[:,0]
    ok = det < -1
    a,u,v,det = (x[ok] for x in (a,u,v,det))
    def covered(p):
        x,y,z = p
        i = ((x-a[:,0])*v[:,2]-(z-a[:,2])*v[:,0])/det
        j = (u[:,0]*(z-a[:,2])-u[:,2]*(x-a[:,0]))/det
        height = a[:,1]+i*u[:,1]+j*v[:,1]
        return np.any((i>=0)&(j>=0)&(i+j<=1)&(abs(y-height)<5))
    count = 0
    for g in [ms[65],ms[66]]:
        vert = g['pos'][g['tri']]
        p,q,r = vert.transpose(1,0,2)
        flat = (np.cross(q-p,r-p)[:,1]>0)&(abs(vert[:,:,1]-8).max(1)<1.5)
        assert all(covered(x) for x in vert[flat].mean(1))
        count += flat.sum()
    assert count == 181
    top = ms[66]['pos'][ms[66]['tri'][160]]
    bottom = ms[69]['pos'][ms[69]['tri'][-1]]
    assert np.array_equal(top[:,::2],bottom[:,::2])
    assert np.all(top[:,1]>bottom[:,1]+.6)
    for face,soil,frost in [(596,476,171),(597,483,181)]:
        p,q,r = ms[41]['pos'][ms[41]['tri'][face]].astype(float)
        normal = np.cross(q-p,r-p)
        normal /= np.linalg.norm(normal)
        decal = ms[63]['pos'][ms[63]['tri'][soil]]
        assert ((decal-p)@normal>1.15).all()
        assert (ms[10]['v'][ms[10]['tri'][frost],23]==0).all()
    print('Area 5    All 181 flat face centers in the two adjoining floor batches supported.')
    print('          Wall overlay separated and pale glaze absent at both overlapping triangles.')
def depths(h,origin,d):
    a,b,c=(h['pos'][h['tri']].astype(float)-origin).transpose(1,0,2)
    # Inverse triangle matrices map a ray direction to barycentric
    # coefficients divided by distance.
    mat=np.linalg.inv(np.stack([a,b,c],axis=2)).reshape(-1,3)
    data=[]
    for s in range(0,len(d),384):
        w=(mat @ d[s:s+384].T).reshape(len(a),3,-1)
        invdist=np.where(w.min(1)>=-1e-10,w.sum(1),0).max(0)
        data.append(1/np.maximum(invdist,1.e-20))
    return np.concatenate(data)

def sky(ms):
    a,e = np.meshgrid(np.deg2rad(np.arange(.5,360,2)), np.deg2rad(np.arange(-1,90)))
    rays = np.stack([np.cos(e)*np.sin(a),np.sin(e),np.cos(e)*np.cos(a)],axis=-1).reshape(-1,3)
    origins = [[0,0,0],[-2880,160,905],[1960,170,-3800],[-1210,105,-5200],[2100,105,3900]]
    for pos in origins:
        base,mist,cap = [depths(ms[j],pos,rays) for j in (57,58,59)]
        assert (base<80000).all() and (base-mist>400).all()
        mask = cap<80000
        assert mask.sum()>14000 and (mist[mask]-cap[mask]>900).all()
    assert np.all(ms[59]['v'][ms[59]['pos'][:,1]<6000,23]==0)
    print('Area 8    Cloud cap and haze in order on 81,900 test rays from five viewpoints.')

def check(src,path):
    if not __debug__:raise ValueError('Enable assertions')
    with ZipFile(path) as z:
        assert z.namelist()==[BASE%i for i in HASH] and z.testzip() is None
    same = 0
    for i in HASH:
        v16 = original(src,i)
        v17 = load(path,BASE%i)
        before,after = rows(v16),rows(v17)
        for a,b in zip(before,after,strict=True):
            assert a[:2] == b[:2]
            if a[1]!=MOD:
                assert a[2]==b[2]
                same+=1
        assert rows(edit(i,v16))==after
        m,n = parse(before),parse(after)
        assert m['vertices']==n['vertices'] and n['edges']-m['edges']=={5:1,7:-1,8:0}[i]
        assert m['material_names']==n['material_names']
        ms = n['mesh_list']
        for j,(a,b) in enumerate(zip(m['mesh_list'],ms,strict=True)):
            assert np.isfinite(b['pos']).all() and np.isfinite(b['uv']).all()
            assert (a['tex'],a['visible'])==(b['tex'],b['visible'])
            if (i,j)==(5,69):
                assert np.array_equal(b['ids'][:-4],a['ids'])
            elif (i,j)==(7,55):
                assert np.array_equal(b['tri'],np.delete(a['tri'],12,axis=0))
                assert np.array_equal(np.where(a['ids']!=b['ids'])[0],[31])
            else:
                assert np.array_equal(a['ids'],b['ids'])
            if i==8 and 27<=j<=35:
                assert b['mat']==ms[26]['mat'] and b['tex']=='ki'
            else:
                assert a['material']==b['material']
            if (i,j)==(5,10):
                assert np.array_equal(a['v'][:,:23],b['v'][:,:23])
            elif (i,j)==(5,63):
                assert np.array_equal(a['v'][:,4:],b['v'][:,4:])
                assert abs(a['pos']-b['pos']).max()<=1.251
            elif i==8 and j in (58,59):
                assert np.array_equal(a['v'][:,12:],b['v'][:,12:])
            else:
                assert np.array_equal(a['v'],b['v'])
        if i==5:cave(ms)
        if i==7:print('Area 7    One isolated ice face removed. All other faces and every vertex identical.')
        if i==8:
            sky(ms)
            pines = [g for g in ms if g['tex']=='ki']
            assert len(pines)==12 and all(g['mat'][7]>>24==0x8d for g in pines)
            print('          All 12 pine batches use cutouts. Nine batches updated, 349 triangles.')
    print(f'ZIP       Three room models changed. All {same} other archive members match v16.')
    print('          No shared map, collision, transitions, quest, save or executable files included.')
    print('Checks passed. In-game testing in Suyu is still needed.')

if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('python check17.py V16 V17_ZIP')
    check(*sys.argv[1:])
