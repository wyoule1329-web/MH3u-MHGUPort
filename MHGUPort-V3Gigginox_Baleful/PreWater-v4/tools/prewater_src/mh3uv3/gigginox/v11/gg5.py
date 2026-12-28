"""Fit the Giggi rig, retaining the controller's movement tracks and event times."""
from review import world
import numpy as np
def vertices(m):
 v=np.frombuffer(m['vb'],'u1',28*m['vertices']).reshape(-1,28)
 pt=np.column_stack([v[:,:6].copy().view('<i2')/32767,np.ones(len(v))])
 idx=v[:,16:20]
 a=np.column_stack([v[:,6:8].copy().view('<i2')/32767,v[:,24:28].copy().view('<f2')])
 wt=np.column_stack([a,1-a.sum(1)])
 q=np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
 src=np.zeros((m['bones'],4,len(pt)))
 for k in range(m['bones']):
  src[k]=(q[k]@pt.T)*((idx==k)*wt).sum(1)
 return src.reshape(-1,len(pt))
def points(m,src,d,i,f):
 mat=world(m,d,i,np.arange(f))
 return (mat[:,:,:3,:].transpose(0,2,1,3).reshape(-1,4*m['bones'])@src).reshape(f,3,-1)
