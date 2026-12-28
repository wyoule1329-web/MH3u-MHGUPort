"""Check skin attachment at every decoded initial pose using the final vertex stream."""
from dragon import *
from actor import ROOT
import surface
from poses import coords as pose
import sys; r=read((ROOT/(HARC if '--holy' in sys.argv else JARC)).read_bytes())[1]
m=tm.parse(r[33][2])
t,sk=surface.triangles(m)
def weights(row):
 a=np.array([row[6:8].copy().view('<i2')[0]/32767,*row[24:28].copy().view('<f2')])
 w=np.zeros(42)
 np.add.at(w,row[16:20],np.r_[a,1-a.sum()])
 return w
def mark(h,v):
 pos=(np.array(h)-m['aabb'][:3])/m['invbind'][0][0]
 return np.outer(weights(v),np.r_[pos,1.])
deltas=[]
for z in m['mesh_list']:
 if z['group']in points:
  xx,zz=points[z['group']]
  i,h,wt=surface.surface(t,xx,zz)
  anchor=mark([xx,h,zz],verts(m,z)[0])
  body=sum(p*mark(a,v)for p,a,v in zip(wt,t[i],sk[i]))
  deltas.append(anchor-body)
inv=np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
values=[]
for k,_,d in r:
 if d[:4]!=b'LMT\0':continue
 for j in clips(d,'<'):
  if j in (0,0xffffffff):continue
  mats=pose(m,d,j,'<')@inv
  values.append(np.linalg.norm(np.einsum('bij,nbj->ni',mats,deltas)[:,:3],axis=1))
assert len(values)==87 and len(deltas)==8
print('Max anchor deviation in model units',np.max(values,axis=0).round(2))
assert np.isfinite(values).all() and np.max(values)<55
print('PASS all 696 motion-start anchor checks within the 55-unit seating depth.')
