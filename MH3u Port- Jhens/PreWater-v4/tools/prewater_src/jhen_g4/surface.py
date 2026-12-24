"""Seat the MH3U mining markers on the Jhen skin close to the siege interaction points."""
from bones import *
from functools import lru_cache
# Mesh groups 8..14 follow the seven random points. The eighth
# outcrop corresponds to the breakable face on group 2.
points={8:(250,1260),9:(-585,350),10:(97,2830),11:(-178,-420),
        12:(200,-910),13:(-150,-1890),14:(230,-2260),2:(-162,2329)}
def coords(m,z):
 return verts(m,z)[:,:6].copy().view('<i2')/32767*m['invbind'][0][0]+m['aabb'][:3]
def triangles(m):
 tri=[];skins=[]
 for z in m['mesh_list']:
  if z['group']!=0 or z['drawMode']==0xe4c0 or z['material']==5:continue
  p=coords(m,z)
  idx=np.array(list(model.strip_triangles(m['ib'],z['indexStart'],z['numIndices'])))-z['vertexStart']
  tri.append(p[idx]);skins.append(verts(m,z)[idx])
 return np.concatenate(tri),np.concatenate(skins)
@lru_cache(None)
def body():return triangles(tm.parse(x))
def surface(t,xx,zz):
 u,v,w=t.transpose(1,2,0);v=v-u;w=w-u
 D=v[0]*w[2]-w[0]*v[2]
 dx=xx-u[0];dz=zz-u[2]
 with np.errstate(divide='ignore',invalid='ignore'):
  a=(dx*w[2]-dz*w[0])/D;b=(dz*v[0]-dx*v[2])/D
  h=np.where((a>=0)&(b>=0)&(a+b<=1),u[1]+v[1]*a+w[1]*b,-np.inf)
 i=np.argmax(h)
 assert np.isfinite(h[i])
 return i,h[i],(1-a[i]-b[i],a[i],b[i])
def seat(a,v,group):
 t,sk=body();x0,z0=points[group];j,h,wt=surface(t,x0,z0)
 # Blend the surface triangle's rig weights at the anchor. Every vertex
 # on this marker receives the same weights so the stone stays rigid.
 W=np.zeros(44)
 for coeff,z in zip(wt,sk[j]):
  l=[z[6:8].copy().view('<i2')[0]/32767,*z[24:28].copy().view('<f2').astype(float)]
  np.add.at(W,z[16:20],coeff*np.array([*l,1-sum(l)]))
 ix=W.argsort()[::-1][:3];w=np.maximum(W[ix],0);w/=w.sum()
 v[:,16:20]=[*(int(n) for n in ix),0]
 v[:,6:8]=np.array([int(w[0]*32767)],'<i2').view('u1')
 v[:,24:28]=np.array(w[1:],'<f2').view('u1')
 # Bury the foot by one third of the stone height.
 a[:,0]+=x0-(a[:,0].max()+a[:,0].min())/2
 a[:,2]+=z0-(a[:,2].max()+a[:,2].min())/2
 a[:,1]+=h-55-a[:,1].min()
