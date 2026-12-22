from go import *
def obstacles(a,p):
 t,i,att=geom(a,True)
 cm=(att[i,0]&65535)!=0x3f
 points=t[cm]
 seg=points[:,[0,1,2]];tail=points[:,[1,2,0]]
 u=(seg[:,:,1]>p[1]+80)!=(tail[:,:,1]>p[1]+80)
 k=seg[u];v=tail[u]-k
 coords=(k+v*((p[1]+80-k[:,1])/v[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
 b=coords[:,0];e=coords[:,1]-b
 dist=np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
 return min(dist,default=999)
def approach_checks(exits,arrivals):
    # Test serialized cylinders along each reverse arrival's path back out.
    # Require smooth floors and body clearance through, not just up to, the rim.
    checks=[]
    for (u,v),(p,r,h) in sorted(exits.items()):
        start=np.array(DROPS[u,v,no][0],float) if (u,v,no) in DROPS else arrivals[v,u]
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
    return checks
if __name__=='__main__':
 ar={(u,d):np.array(to) for u,d,p,r,h,to,yaw in paths(e)}
 seen=set()
 for u,d,p,r,h,to,yaw in paths(e):
    no=int((u,d) in seen);seen.add((u,d))
    c=approach_checks({(u,d):(np.array(p),r,h)},ar)[0]
    if min(c[3:])<85:print(u,d,no,c)
    for (i,j),pos in ar.items():
        if j==u and abs(pos[1]-p[1])<1000 and np.linalg.norm((p-pos)[::2])<r+225:print('RETURN',u,d,i)
