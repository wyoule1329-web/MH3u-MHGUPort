from magma import *
import terrain
for a in [3,4,5,6,7,8,9,10]:
 print('Room',a,flush=True)
 rows,_=terrain.layers(a)
 for j,(sky,nm,k,bl,p,n,uv,c,ix) in enumerate(rows):
  tri=p[ix.reshape(-1,3)]
  t=uv[ix.reshape(-1,3)].astype(float)
  norms=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  area=np.linalg.norm(norms,axis=1)
  det=abs(np.linalg.det(np.array([t[:,1]-t[:,0],t[:,2]-t[:,0]]).transpose(1,0,2)))
  mis=np.where((area>10000)&(det*8000**2<area))[0]
  item=k.split('/')[-1].replace(f'm05a{a:02}d-t-','').replace('_BM','')
  def fmt(vec):return ','.join(map(str,np.round(vec/100).astype(int)))
  print(j,item,nm[8:],int(bl),len(p),fmt(p.min(0)),fmt(p.max(0)),int(area[mis].sum()*100/max(area.sum(),1)),int(area[abs(norms[:,1])<.7*area].sum()*100/max(area.sum(),1)),c[:,3].max(),c[:,3].min())
