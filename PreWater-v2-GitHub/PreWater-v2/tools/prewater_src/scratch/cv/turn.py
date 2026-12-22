import walk
from go import *
ar={(u,d):np.array(to) for u,d,p,r,h,to,yaw in paths(e)}
walk.no=0
for u,d,p,r,h,to,yaw in paths(e):
 if (u,d) not in [(0,1),(3,4),(4,7),(7,8),(9,10),(10,9)]:continue
 start=ar[d,u]
 for deg in [0,8,-8,16,-16,24,-24,32,-32]:
    axis=p-start;axis[1]=0;axis/=np.linalg.norm(axis)
    theta=np.deg2rad(deg);a=axis*np.cos(theta)+np.array([-axis[2],0,axis[0]])*np.sin(theta)
    q=start+a*(r+315);q[1]-=220
    c=walk.approach_checks({(u,d):(q,r,h)},ar)[0]
    print(u,d,deg,c[3:])
    if min(c[3:])>=85:break
