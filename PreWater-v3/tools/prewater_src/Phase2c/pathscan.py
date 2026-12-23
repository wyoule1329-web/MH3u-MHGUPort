from base import *
from scipy.ndimage import distance_transform_edt
from scipy.spatial import ConvexHull
def data(n):return get(NX+n)
STEP=40
def xyz(b):
    s=sbc.parse(b)
    attr=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    i=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:10]
    vs=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
    return vs[i[:,:3]].astype(float),i[:,3],attr
def visual(m,a):
 raw=data(f'arc/stage/m{m}d/a{a:02}.arc')
 rows=list(arc(raw))
 o=mod.parse(next(b for n,t,b in rows if n.endswith(f'm05a{a:02}d') and t==MOD))
 lib=next(b for n,t,b in rows if n.endswith(f'm05a{a:02}d') and t==MRL)
 to,mo=struct.unpack_from('<II',lib,20)
 verts=np.frombuffer(o['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
 for z in o['mesh_list']:
  j=z['material']
  w=struct.unpack_from('<15I',lib,mo+60*j)
  tid=u(lib,w[13]+(88 if w[2]==608 else 124))-1
  path=lib[to+76*tid+12:to+76*tid+76].split(b'\0')[0].decode().lower()
  if z['alpha']!=0 and not any(k in path for k in ['iwa','rock','stone','kabe','kiboku','taiboku','miki','bould']):continue
  ind=np.frombuffer(o['ib'],'<u2',z['numIndices']+1,z['indexStart']*2).reshape(-1,4)[:,:3]
  yield verts[ind].astype(float)
def raster(tris,org,dim):
 # Project the triangles onto a sampling grid. Return grid indices and height at each covered point.
 mi=np.maximum(0,np.ceil((np.min(tris,axis=1)[:,::2]-org)/STEP-1e-6).astype(int))
 ma=np.minimum(dim-1,np.floor((np.max(tris,axis=1)[:,::2]-org)/STEP+1e-6).astype(int))
 sizes=np.maximum(0,ma-mi+1)
 n=sizes.prod(1)
 for kk in range(0,len(n),256):
  counts=n[kk:kk+256]
  if not counts.sum():continue
  ix=np.repeat(np.arange(kk,kk+len(counts)),counts)
  k=np.arange(len(ix))-(np.cumsum(counts)-counts)[ix-kk]
  i,j=mi[ix].T;i=i+k%sizes[ix,0];j=j+k//sizes[ix,0]
  a,b,c=tris[ix].transpose(1,0,2);b=b-a;c=c-a
  x=org[0]+STEP*i-a[:,0];z=org[1]+STEP*j-a[:,2]
  det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
  with np.errstate(invalid='ignore',divide='ignore'):
   u=(x*c[:,2]-z*c[:,0])/det;w=(z*b[:,0]-x*b[:,2])/det
   ok=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001)
   y=a[:,1]+u*b[:,1]+w*c[:,1]
  yield i[ok],j[ok],y[ok]
class Room:
 def __init__(self,mp,m,a):
  self.m,self.a=m,a
  t,ix,g=xyz(room(a,'a-g00'))
  valid=(g[ix,0]&255!=123)&(g[ix,2]!=4)
  self.tri=t=t[valid]
  org=np.floor(t.min((0,1))[::2]/STEP)*STEP-200
  self.org=org
  dim=np.ceil((t.max((0,1))[::2]+200-org)/STEP).astype(int)
  floor=np.full(dim,-np.inf)
  from scipy.spatial import cKDTree
  nodes=np.array([x['pos'] for x in waypoint.parse(mp[ww(a)])['nodes']])
  query=np.indices(dim).transpose(1,2,0)*STEP+org
  nearest,ids=cKDTree(nodes[:,::2]).query(query)
  ref=nodes[ids,1]
  delta=np.full(dim,np.inf)
  for i,j,y in raster(t,org,dim):
   diff=abs(y-ref[i,j])
   np.minimum.at(delta,(i,j),diff)
   good=diff<=np.minimum(delta[i,j],np.minimum(950,220+.42*nearest[i,j]))
   floor[i[good],j[good]]=y[good]
  self.floor=floor
  wall,iw,gw=xyz(room(a,'a-w00'))
  wall=wall[(gw[iw,0]&255)!=63]
  occ=~np.isfinite(floor)
  for ax in range(2):
   sl0,sl1=(slice(1,None),slice(None)),(slice(None,-1),slice(None))
   with np.errstate(invalid='ignore'):bad=abs(floor[sl0[::1-2*ax]]-floor[sl1[::1-2*ax]])>80
   occ[sl0[::1-2*ax]]|=bad;occ[sl1[::1-2*ax]]|=bad
  def index(p):return np.rint((p-org)/STEP).astype(int)
  def marks(tr,visual):
   for i,j,y in raster(tr,org,dim):
    h=y-floor[i,j]
    ok=(h>=105)&(h<(470 if visual else 290))
    occ[i[ok],j[ok]]=1
   if not visual:
    for poly in tr:
     length=int(max(np.ptp(poly[:,::2],axis=0))/25)+2
     pts=np.linspace(poly[:,::2].min(0),poly[:,::2].max(0),length)
     pair=sorted(poly,key=lambda p:p[np.argmax(np.ptp(poly,axis=0)[::2])*2])
     ij=index(np.linspace(pair[0][::2],pair[-1][::2],length))
     i,j=ij[((ij>=0)&(ij<dim)).all(1)].T
     ok=(floor[i,j]+60<poly[:,1].max())&(floor[i,j]+250>poly[:,1].min())
     occ[i[ok],j[ok]]=1
  marks(wall,False)
  self.solid=np.vstack(list(visual(m,a)))
  marks(self.solid,True)
  self.open=distance_transform_edt(~occ)*STEP
  self.pts=[np.array(x['pos']) for x in waypoint.parse(mp[ww(a)])['nodes']]
  self.original=len(self.pts)
  self.idx=index
 def at(self,v):return self.open[tuple(self.idx(v[::2]))]
 def point(self,i):
  x,z=np.array(i)*STEP+self.org
  return np.array([x,self.floor[tuple(i)],z])
 def line(self,p,q):
  a=self.idx(p[::2]);b=self.idx(q[::2])
  x,z=np.rint(np.linspace(a,b,2+int(np.linalg.norm(a-b)*2))).astype(int).T
  return self.open[x,z].min()
if __name__=='__main__':
 r=Room(stage(),40,7)
 print('grid',r.org,r.open.shape)
 for i,p in enumerate(r.pts):
  print(i,round(r.at(p)),{k:int(r.line(p,r.pts[k]))for k,*_ in waypoint.parse(stage()[ww(7)])['nodes'][i]['links'] if k>i})
 for k in (14,15,16):
  z=r.pts[k]
  print(k,'to exits',[int(r.line(z,r.pts[j]))for j in (27,28,29,30)])
