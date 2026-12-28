from verify import *
def approach_checks(exits,arrivals):
    # Test serialized cylinders along each reverse arrival's path back out.
    # Require smooth floors and body clearance through, not just up to, the rim.
    checks=[]
    for (u,v),(p,r,h) in sorted(exits.items()):
        start={(0,9):np.array([-1120.,18.,790.]),(10,8):np.array([-3700.,-20.,-1170.])}.get((u,v),arrivals.get((v,u)))
        axis=p-start
        axis[1]=0.
        gap=np.linalg.norm(axis)-r
        axis/=np.linalg.norm(axis)
        assert gap>200
        side=np.array([-axis[2],0.,axis[0]])
        tri,ix,att=geom(u)
        valid=tri[(att[ix,2]&0x8000)==0]
        def walk(offset):
            last=start[1];margin=9999
            for s in np.linspace(0,gap+105,16):
                point=start+axis*s+side*offset
                floors=vertical(valid,point[0],point[2])
                if not len(floors):return -1
                point[1]=min(floors,key=lambda y:abs(y-last))
                if abs(point[1]-last)>55:return -2
                last=point[1]
                margin=min(margin,obstacles(u,point))
                if s>=gap and not (0<point[1]-p[1]<h*.5):return -3
            if np.linalg.norm((point-p)[::2])>=r-20:return -4
            return int(margin)
        lanes=[walk(x) for x in (-140.,-70.,0.,70.,140.)]
        checks.append((DISPLAY[u],DISPLAY[v],round(gap),*lanes))
    return checks

edges=list(paths(ELF.read_bytes()))
for row in approach_checks({(u,v):(np.array(p),r,h) for u,v,p,r,h,_,_ in edges},{(u,v):np.array(t) for u,v,_,_,_,t,_ in edges}):print(*row)
