from layout import *
def corridor(s,x,z,yaw,ds):
 result=[]
 for d in ds:
  p=[x,z]+d*axis(yaw)
  h=s.floor(p)
  if not np.isfinite(h) or abs(h-s.ref[1])>400:
   result.append([0,0,0,0,0]);continue
  w=min(min(distance(cut(s.wall,h+dy),p),default=9999)for dy in [25,70,120])
  q=np.array([*s.boxes,*s.bed]+([ROUTE[0]]if s.i==42 else []))
  r=min(np.linalg.norm(q-p,axis=1))
  e=min(np.linalg.norm(np.array(g[1:4:2])-p)-g[-2] for g in s.ex)
  result.append([h,w,r,e,min(np.linalg.norm(s.boxes-p,axis=1))])
 return np.array(result)
if __name__=='__main__':
 for i in MAPS:
  s=Site(i)
  x,h,z,yaw=s.ref
  for ang in {38:[110,105,98,93],39:[0,330,320,312],40:[255,250,245,240],42:[180,185,190,196]}[i]:
   a=corridor(s,x,z,ang*65536/360,np.arange(-1300,1801,20))
   ok=(a[:,1]>=150)&(a[:,2]>=305)&(a[:,3]>=140)
   low=next((k for k in range(65,-1,-1) if not ok[k]),-1)
   high=next((k for k in range(65,len(a)) if not ok[k]),len(a))
   print(i,ang,round(s.floor([x,z])),(low-64)*20,(high-66)*20,'min wall and object distance at -400..850',a[45:108,1:3].min(0).round())
