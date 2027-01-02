"""Data, floor, collision and room traversal checks for the ZIP. No engine required."""
from build13 import *
from traverse import Area
from collections import defaultdict

def walk(terrain,exits,k,start,end,trigger=True):
    a,b=k
    p=np.array(start,dtype=float)
    last=p[1]
    minwall=1e6;minabove=1e6
    normal=False;narrow=False;spatial=False
    x,y,z,r,h=exits[k]
    for v in np.linspace(start,end,1+max(24,math.ceil(np.linalg.norm(end-p)/12))):
        v[1]=last
        v[1]=floor(terrain[a,'g'],v)
        assert abs(v[1]-last)<26,(k,'step')
        last=v[1]
        minwall=min(minwall,clearance(terrain[a,'w'],v))
        got=[j for (i,j),e in exits.items() if i==a and inside(v,e)]
        assert not got or (trigger and got==[b]),(k,'wrong gate',got)
        assert not normal or got
        if got:
            normal=True
            dist=np.hypot(x-v[0],z-v[2])
            minabove=min(minabove,y+h*.5-v[1]-150)
            if dist<r*.5 and y+40<v[1] and v[1]+150<y+h*.5:narrow=True
            if math.hypot(dist,v[1]+80-y)<r:spatial=True
    if trigger:assert normal and narrow and spatial and minabove>5,(k,normal,narrow,spatial,minabove)
    assert minwall>70,(k,'clearance',minwall)
    return minwall,minabove

def test_archive(old,new):
    assert sha(old)==BEFORE
    assert build(old)==new
    a,prev,land0=planes(old)
    b,e,land=planes(new)
    assert prev.keys()==e.keys()==CAP.keys() and land0==land
    assert set(a)==set(b)==set(range(10))
    edits=0
    for i,(x,y) in enumerate(zip(entries(old),entries(new),strict=True)):
        assert x[:2]==y[:2]
        if x[1]!=SIS:
            assert x[2]==y[2]
            def payload(buf):
                n,_,o=u('<3I',buf,12+80*i+68)
                return buf[o:o+n]
            assert payload(old)==payload(new)
        else:
            original=x[2];check=bytearray(y[2])
            for j in list(positions(original))[1]:
                assert u('<I',check,j)[0]==0 and check[j+16]==0 and u('<H',check,j+18)[0]==0
                for lo,hi in [(4,16),(20,28)]:
                    check[j+lo:j+hi]=original[j+lo:j+hi]
                edits+=1
            assert check==original
    assert edits==28
    for k,v in e.items():
        assert k[::-1]in e and v[4]==1100.
        for other,w in e.items():
            if k[0]==other[0] and other!=k:
                assert np.hypot(v[0]-w[0],v[2]-w[2])>v[3]+w[3],(k,other,'overlap')
    print('PASS   The update rebuilds exactly. 28 exit volumes changed in 10 records. 527 other archived resources retain their original compressed data.')
    print('PASS   All destinations, 28 landings, facings, original cart/quest start, collision, AI records and UI maintained. No two outgoing exits overlap.')
    return e,land

def network(e,land,base,geo):
    reach={};stats=defaultdict(dict);ways=0
    for i in range(10):
        # Two grid pitches and different player margins guard against a
        # lucky alignment of cell centers at the mouth of a tunnel.
        for pitch,margin in [(30,95.),(20,80.)]:
            area=Area(geo,i,land,pitch,margin)
            ids,hits,openroom=area.interior(e,land,base)
            assert min(ids.values())>=0 and len(set(ids.values()))==1,(i,ids)
            assert openroom.sum()*pitch**2>1e6
            centers=area.region(area.safe)
            main=area.nearest(centers,next(p for (j,a),p in land.items() if a==i))
            for d,count in hits.items():
                k=i,d; x,y,z,r,h=e[k]
                assert count>20,(k,count)
                center=area.nearest(centers,(x,floor(geo[i,'g'],(x,y,z)),z),pitch*1.5)
                assert center==main,(k,'center blocked',pitch)
                # Flood to the inner half through the selected trigger only.
                # No path may pass through another destination to get there.
                D=(area.x-x)**2+(area.z-z)**2
                inside=(D<=r*r)&(area.y>y)&(area.y<y+h)
                tight=(D<(.5*r)**2)&(area.y>y+40)&(area.y+150<y+.5*h)
                regions=area.region(openroom|(area.safe&inside))
                interior_id=regions[openroom][0]
                good=(regions==interior_id)&tight
                safe_cells=int(good.sum())
                assert safe_cells>=12,(i,d,'narrow',safe_cells)
                if pitch==20:
                    ways+=sum(1 for _,a in land if a==i)
                    stats[k]['cells']=safe_cells
        reach[i]={b for (a,b) in e if a==i}
    for i in reach:
        seen={i}
        for _ in range(10):seen|=set().union(*(reach[a] for a in seen))
        assert len(seen)==10
    print(f'PASS   All {ways} entry and exit combinations connect across the room on both floor grids. Includes camp start, every return route and all earlier interior approach points.')
    print('PASS   Every trigger center lies on connected walkable ground. Each exit has a reachable inner half with room above a 150-unit hunter. All areas can reach camp.')
    return stats

def verify(previous,update,baseline):
    if not __debug__:raise RuntimeError('Use Python without -O.')
    with ZipFile(update)as z:assert z.namelist()==[MAP] and z.testzip() is None
    old=get_map(previous);new=get_map(update);prior=get_map(baseline)
    assert sha(prior)=='f0b87b77eb99221f667f5267a1e852b1b58f10101339f28e233f376c2094958f'
    e,land=test_archive(old,new)
    _,_,v11=planes(prior)
    terrain=collision(entries(new))
    results=network(e,land,v11,terrain)
    values=[]
    for k in sorted(e):
        i,b=k
        x,y,z,r,h=e[k]
        p=np.array(land[b,i][:3]);center=np.array([x,y,z])
        f=center-p;f[1]=0
        length=np.linalg.norm(f);f/=length;t=np.array([-f[2],0,f[0]])
        assert clearance(terrain[i,'w'],np.array([x,floor(terrain[i,'g'],center),z]))>=120
        gap=min(math.hypot(p[0]-c[0],p[2]-c[2])-c[3] for (u,d),c in e.items() if u==i)
        assert gap>=300
        # Moving forward from the arrival and walking inward must not trigger.
        angle=land[b,i][3]*math.pi/32768
        yaw=np.array([math.sin(angle),0,math.cos(angle)])
        walk(terrain,e,k,p,p+250*yaw,False)
        walk(terrain,e,k,p,np.array(v11[b,i][:3]),False)
        # Player approaches from the clear side and on both flanks.
        end=p+f*(length-r*.38)
        trials=[walk(terrain,e,k,p,end+n*t)for n in [-65.,0.,65.]]
        values.append((i,b,round(gap),round(min(c[0]for c in trials),1),round(min(c[1]for c in trials),1),results[k]['cells']))
    # Additional straight approaches through the opening reported in Area 1.
    for x in range(900,1401,100):
        for z in range(-2550,-4401,-25):
            point=np.array([x,0.,z])
            point[1]=floor(terrain[1,'g'],point)
            assert clearance(terrain[1,'w'],point)>=80
            hits=[dst for (room,dst),trig in e.items() if room==1 and inside(point,trig)]
            if hits:
                assert hits==[3]
                break
        else:raise AssertionError(('1 to 3',x))
    print('PASS   Six additional straight lines through the 1 to 3 opening reached only Area 3 before wall contact.')
    print('PASS   84 sampled approaches met only the intended exit, including a half-radius and lower-half-height stress check plus a separate spherical contact test.')
    print('PASS   28 arrival heading walks and 28 paths to the prior interior positions stay clear of exits. Minimum gap from spawn to any return is',min(v[2]for v in values),'units.')
    print('These are offline geometric checks. Conservative volumes are test assumptions. No game or Suyu run, timed transition, camera or multiplayer test is claimed.')
    print()
    print('0 = camp. Gap is measured in the starting room from its reverse landing.')
    print('Wall clearance and vertical headroom are sampled minima in map units.')
    print('Cells are reachable inner target cells on the 20-unit grid.')
    print('From   To    Gap   Wall margin    Headroom   Cells')
    for i,b,g,m,h,n in values:print(f'{i:4} {b:4} {g:6} {m:13.1f} {h:11.1f} {n:7}')
if __name__=='__main__':verify(*sys.argv[1:])
