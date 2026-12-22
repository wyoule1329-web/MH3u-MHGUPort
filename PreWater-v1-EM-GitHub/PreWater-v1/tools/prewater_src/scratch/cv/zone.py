from go import *
import walk
walk.no=0
ar={(u,d):np.array(to) for u,d,p,r,h,to,yaw in paths(e)}
for u,d,point in [(3,4,[8067,373,2301]),(10,9,[-694,137,-598])]:
 print(u,d)
 start=ar[d,u]
 for z in (range(1800,3500,100) if u==3 else range(-1700,300,100)):
  row=''
  for x in (range(7250,9300,50) if u==3 else range(-1500,550,50)):
   ys=floorhits(u,[x,0,z]);p=np.array([x,max(ys,default=-9000),z])
   row+='P' if np.linalg.norm((p-point)[::2])<=60 else 'S' if np.linalg.norm((p-start)[::2])<=60 else ' ' if p[1]<-2000 else '#' if obs(u,p)<70 else str(min(9,max(0,round(p[1]/60))))
  print(z,row)
