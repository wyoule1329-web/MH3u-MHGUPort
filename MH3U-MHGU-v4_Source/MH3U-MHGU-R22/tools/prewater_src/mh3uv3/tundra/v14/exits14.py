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

def exit_checks(new,prior):
    assert sha(prior)=='f0b87b77eb99221f667f5267a1e852b1b58f10101339f28e233f376c2094958f'
    _,e,land=planes(new)
    assert set(e)==set(CAP)
    for (i,k),a in e.items():
        for (j,l),b in e.items():
            if i==j and k!=l: assert np.hypot(a[0]-b[0],a[2]-b[2])>a[3]+b[3]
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
