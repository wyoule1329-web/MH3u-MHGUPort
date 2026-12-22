from go import *
import walk
walk.no=0
ar={(u,d):np.array(to) for u,d,p,r,h,to,yaw in paths(e)}
u,d=10,9;point=np.array([-694,137,-598])
start=ar[d,u]
options=[]
for deg in range(-60,-29):
 axis=np.array([np.sin(np.radians(deg)),0,-np.cos(np.radians(deg))])
 for r in [185,200,220,235,250,280]:
  for gap in [215,225,240,265]:
   q=start+[0,-160,0]+axis*(r+gap)
   distance=np.linalg.norm((q-point)[::2])-r
   if distance<100:continue
   c=walk.approach_checks({(u,d):(q,r,700)},ar)[0]
   if min(c[3:])>=80:options.append((round(distance),min(c[3:]),r,deg,gap,(q-start).round().astype(int).tolist(),c))
print(sorted(options,reverse=True)[:4])
