"""Check the actual v15 overlay, without launching a game."""
from build15 import *
from build13 import clearance,planes,get_map,inside,floor,u
from check14 import climb,parsed,exit_checks
from drop15 import item,rim,DROPS,SPANS,outward
from terrain15 import SDL,MOD,MRL
from light15 import LIGHT
from struct import iter_unpack
import numpy as np
import sbc,sdl
def descent(data):
    low,lm,high,hm,wall0,f0,land=climb(data)
    stage=rows(data)
    w=item(stage,'w')[1];ground=item(stage,'g')[1]
    g=geometry(ground)
    s=sbc.parse(w)
    groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    assert groups[12].tolist()==[0x20004f1,0,0x30000,0,0,0,44862256,0]
    ids=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,9]
    t=geometry(w);ledges=t[ids==12]
    spans=rim(ground)
    assert len(ledges)==2*len(DROPS)
    walls=t[ids!=12]
    _,ex,_=planes(data)
    count=0;gap=10000
    for j in sorted(DROPS):
        a,b=spans[j]
        f=outward(a,b)
        edgeverts=np.array([a,b,a+[0,200,0],b+[0,200,0]])
        close=(np.linalg.norm(ledges[:,:,None]-edgeverts,axis=-1).min(axis=2)<.01).all(axis=1)
        strip=ledges[close]
        assert len(strip)==2
        for a1,b1,c1 in strip:
            n=np.cross(b1-a1,c1-a1);n/=np.linalg.norm(n)
            assert n@f<-.999
        for x in (.43,.5,.57):
            p=a*(1-x)+b*x
            q=p-f*200;q[1]=floor(g,q)
            assert high.nearest(np.where(hm,1,-1),q,40)==1
            for dist in (320,470,620):
                end=p+f*dist;end[1]=0;end[1]=floor(g,end)
                assert 440<p[1]-end[1]<545 and low.nearest(np.where(lm,1,-1),end,50)==1,(j,end)
                assert not any(inside(end,v)for (k,l),v in ex.items() if k==7)
                for d in np.arange(-240,dist+1,20):
                    q=p+f*d
                    if d<0:q[1]=floor(g,q)
                    else:
                        u=d/dist
                        q[1]=(1-u*u)*p[1]+u*u*end[1]+4*60*u*(1-u)
                    # Treat the directional jump trigger as passable. All
                    # ordinary walls, climb contact and end stops remain.
                    clear=clearance(walls if abs(d)<100 else t,q)
                    assert clear>70,(j,x,dist,d,clear)
                    gap=min(gap,clear)
                count+=1
    print('PASS   %d linked stretches, %d edge sections. %d sample arcs with at least %.1f units of wall clearance.'%(len(SPANS),len(DROPS),count,gap))
    print('       Each launch and landing joins the correct walkable region. Tests assume the engine accepts the directional jump type.')
def compare(i,a,b):
    m,n=parsed(a),parsed(b)
    assert m['material_names']==n['material_names'] and m['meshes']==n['meshes']
    assert max(n['vertices'],n['indices'])<65535 and n['edges']==sum(len(h['tri'])for h in n['mesh_list'])
    total=0
    for j,(h,k)in enumerate(zip(m['mesh_list'],n['mesh_list'],strict=True)):
        old=len(h['v']);ni=len(h['ids'])
        assert np.isfinite(k['pos']).all()and np.isfinite(k['uv']).all()
        assert np.array_equal(h['pos'][:,::2],k['pos'][:old,::2])
        assert abs(k['pos'][:old,1]-h['pos'][:,1]).max()<=1.7
        assert np.array_equal(h['ids'],k['ids'][:ni])
        assert np.array_equal(h['v'][:,23],k['v'][:old,23])or (i==7 and j in (60,61))
        if i==2 and j==68:
            assert h['tex']=='' and k['tex']=='kouri' and np.ptp(k['uv'],axis=0).min()>.4
        else:assert k['material']==h['material'] and h['tex']==k['tex']
        if i==7 and j in (60,61):
            assert k['mat'][3]==0x23baf188 and h['mat'][3]==0xd3b1d18e and k['v'][:,23].max()<=62
        elif i==2 and j==68:assert k['mat']==m['mesh_list'][27]['mat']
        else:assert k['mat']==h['mat']
        if i==8 and j==41:assert np.array_equal(h['v'],k['v'])
        strips=k['ids'][ni:].reshape(-1,5)
        assert len(k['v'])==old+2*len(strips)
        total+=len(strips)
        if not len(strips):continue
        assert (strips[:,0]==65535).all()
        a0,a1,b0,b1=strips[:,1:].T
        assert (a0<old).all()and (b0<old).all()and (a1>=old).all()and (b1==a1+1).all()
        for s,t in ((a0,a1),(b0,b1)):
            assert np.array_equal(k['v'][s,12:],k['v'][t,12:])
            assert np.all(k['pos'][s,1]-k['pos'][t,1]>4.99)
        for s,t,v in [(a0,a1,b0),(b0,a1,b1)]:
            p=k['pos']
            assert np.all(np.cross(p[t]-p[s],p[v]-p[s])[:,1]>0)
    assert total>0
    print('PASS   Area %d. %d covered edges, original strips retained, added faces up, %d indices.'%(i,total,n['indices']))
    if i in LIGHT:
        def tracks(ar):
            scene=sdl.parse(next(d for n,t,d in ar if t==SDL))
            return {(n.lower(),k):sdl.values(scene,v)for _,n,_,t in sdl.objects(scene)for k,v in t.items()if v['times']}
        x,y=tracks(a),tracks(b)
        assert x.keys()==y.keys()
        for pair in x:
            if x[pair]!=y[pair]:
                assert pair[0]in ('s2-infinitelight','mhfilter','godraysfilter','bloomfilter')
        for pair in [('s2-infinitelight','mColor'),('bloomfilter','mBloomColor')]:
            assert max(x[pair][0][:3])>max(y[pair][0][:3])
        print('       Peak stage light %.2f to %.2f, bloom %.2f to %.2f.'%tuple(max(t[k][0][:3])for k in [('s2-infinitelight','mColor'),('bloomfilter','mBloomColor')]for t in (x,y)))
    return total
def verify(prev,base,patch,prior):
    if not __debug__:raise RuntimeError('Enable assertions')
    print('Tundra v15   |   Offline verification only. No Suyu or console session.\n')
    with ZipFile(patch)as z:assert z.testzip()is None and z.namelist()==list(map(key,HASH))
    stage=rows(original(prev,base,-1))
    total=0
    for i in HASH:
        old=original(prev,base,i)
        new=load(patch,key(i))
        assert new==modify(i,old,stage)
        a,b=rows(old),rows(new)
        changes=[]
        for j,(x,y)in enumerate(zip(a,b,strict=True)):
            assert x[:2]==y[:2]
            if x[2]!=y[2]:changes.append(x[:2])
            else:
                def member(d):
                    n,_,p=u('<3I',d,80+j*80)
                    return d[p:p+n]
                assert member(old)==member(new)
        if i<0:
            assert len(changes)==1 and changes[0][0].endswith('a07d-a-w00')
            assert planes(old)==planes(new)
            print('PASS   Only the Area 7 hunter wall changed in m38.arc. All exit volumes, arrivals, floors, cameras, projectile and navigation records are unchanged.')
            descent(new)
        else:
            assert sorted(t for _,t in changes)==sorted([MOD]+([SDL]if i in LIGHT else[])+([MRL]if i==7 else[]))
            total+=compare(i,a,b)
    print('PASS   %d terrain edge strips. Original texture files and all untouched compressed members verified. All eleven archives rebuild exactly.'%total)
    print('ZIP SHA-256',sha(Path(patch).read_bytes()))
    exit_checks(load(patch,MAP),get_map(prior))
if __name__=='__main__':verify(*sys.argv[1:])
