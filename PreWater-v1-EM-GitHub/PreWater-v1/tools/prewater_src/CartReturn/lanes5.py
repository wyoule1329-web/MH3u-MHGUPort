from layout import *
def options(s,shift=0):
 x,y,z,yaw=s.ref
 ps=np.array([x,z])+axis(yaw)*shift
 hv=s.floor(ps)
 angles=np.arange(0,360,1)
 ax=np.c_[np.sin(np.radians(angles)),np.cos(np.radians(angles))]
 extras=np.vstack([s.boxes,s.bed]+([[ROUTE[0]]]if s.i==42 else []))
 segs=np.vstack([cut(s.wall,hv+y)for y in [20,60,110]])
 boundary=np.concatenate([np.linspace(p,q,2+int(np.linalg.norm(p-q)/16))for p,q in segs])
 from scipy.spatial import cKDTree
 index=cKDTree(boundary)
 ds=np.arange(-1500,2001,10)
 pts=ps+ax[:,None,:]*ds[None,:,None]
 clear=index.query(pts)[0]-155
 for p in extras:clear=np.minimum(clear,np.linalg.norm(pts-p,axis=2)-300)
 for gate in s.ex:clear=np.minimum(clear,np.linalg.norm(pts-gate[1:4:2],axis=2)-gate[-2]-150)
 diff=abs((angles-yaw*360/65536+180)%360-180)
 before=np.min(np.where((ds<0)&(clear<=0),-ds,1510),axis=1)
 after=np.min(np.where((ds>=0)&(clear<=0),ds,2010),axis=1)
 score=np.minimum(before/950,1)+np.minimum(after/1400,1)*1.25-diff/340
 def lane(j):return (int(angles[j]),int(before[j]),int(after[j]))
 return [lane(np.argmin(diff)),lane(np.argmax(score)),lane(np.argmax(np.minimum(before,after)-diff*2)),lane(np.argmax(score-diff/80)) ]
if __name__=='__main__':
 for i in MAPS:
  s=Site(i)
  for d in (0,100,200):print(i,d,options(s,d))
