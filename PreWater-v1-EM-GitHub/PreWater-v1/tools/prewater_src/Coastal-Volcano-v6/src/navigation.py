"""Local paths on the floor of each populated room."""
from fields import *
import waypoint,tour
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

@lru_cache(None)
def area(a):
    tri,ix,att=geom(a)
    solid=(att[ix,2]&0x8000)==0
    if a==6:solid&=att[ix,1]!=4
    return tri[solid]
@lru_cache(None)
def sample(a,x,y,z):
    ys=vertical(area(a),x,z)
    if not len(ys):return None
    fy=min(ys,key=lambda v:abs(v-y))
    p=np.array([x,fy,z])
    if abs(fy-y)>135 or obstacles(a,p)<155:return None
    return p
def visible(a,p,q):
    last=p[1]
    for pt in np.linspace(p,q,2+int(np.linalg.norm((q-p)[::2])/95)):
        r=sample(a,*pt)
        if r is None or abs(r[1]-last)>78:return False
        last=r[1]
    return True
def local(a):
    if a not in tour.wildlife():return waypoint.build(waypoint.make([],[]))
    coords=[]
    for *_,x,y,z,yaw in tour.wildlife()[a]:
        p=sample(a,x,floor(a,(x,y,z)),z)
        assert p is not None
        coords.append(p)
    original=len(coords)
    # Give nearby actors space to roam around their start location. All
    # additional vertices stay on the same surface as the native point.
    for p in coords[:original]:
        for d in [0,2,4,6,1,3,5,7]:
            angle=d*np.pi/4
            q=sample(a,*(p+np.array([620*np.cos(angle),0,620*np.sin(angle)])))
            if q is None or any(np.linalg.norm(pt-q)<470 for pt in coords):continue
            if visible(a,p,q):coords.append(q)
            if len(coords)>=max(5,original*3):break
    def connect():
        edges=[];groups=[{i} for i in range(len(coords))]
        pairs=sorted((np.linalg.norm(p-q),i,j) for i,p in enumerate(coords) for j,q in enumerate(coords) if i<j)
        for length,i,j in pairs:
            if groups[i]==groups[j] and length>1150:continue
            if not visible(a,coords[i],coords[j]):continue
            edges.append((i,j))
            merged=groups[i]|groups[j]
            for k in merged:groups[k]=merged
        return edges,groups
    edges,groups=connect()
    if len(groups[0])<len(coords):
        for mid in ((np.array(coords[i])+coords[j])*.5 for i in range(original) for j in range(i+1,original)):
            for add in [0,600,-600,1200,-1200]:
                q=sample(a,*(mid+[add,0,0]))
                if q is None or any(np.linalg.norm(pt-q)<320 for pt in coords):continue
                if sum(visible(a,q,p) for p in coords[:original])>=2:coords.append(q)
        edges,groups=connect()
    print('Patrol',DISPLAY[a],original,len(coords),len(edges),len(groups[0]),flush=True)
    assert all(len(g)>1 for g in groups)
    return waypoint.build(waypoint.make(coords,edges))
