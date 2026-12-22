from go import *
import walk
walk.no=0
ar={(u,d):np.array(to) for u,d,p,r,h,to,yaw in paths(e)}
for u,d,point in [(3,4,[8067,373,2301]),(10,9,[-694,137,-598])]:
 start=ar[d,u];t,i,at=geom(u)
 print(u,d)
 options=[]
 for dx in range(-240,321,40):
  for dz in range(-360,-1000,-40):
   q=start+[dx,-160,dz];l=np.linalg.norm((q-start)[::2])
   for r in [275,235,200]:
    distance=np.linalg.norm((q-point)[::2])-r
    if not 240<l-r<780 or distance<200:continue
    c=walk.approach_checks({(u,d):(q,r,700)},ar)[0]
    options.append((min(c[3:]),sum(c[3:]),r,round(distance),dx,dz,c))
    break
 print(sorted(options,reverse=True)[:3])
