"""Skeletal sampling and vertex weighting for the ported Switch motions."""
from struct import unpack_from as up
from ref import tools_mod as tm
from keyeval import unpack, sample, clips
from scipy.spatial.transform import Rotation
import numpy as np

def world(m,d,slot,frames):
 p,n,f,l=up('<4I',d,clips(d,'<')[slot])
 local=np.tile(np.array(m['local']).reshape(-1,4,4).transpose(0,2,1),(len(frames),1,1,1))
 goals={}
 for a in range(p,p+36*n,36):
  k,t=d[a+3],d[a+1];dt,x=unpack(d,a)
  v=sample(dt,x,frames,t==0)if len(dt)>1 else np.tile(x[0],(len(frames),1))
  if k==255:continue
  j=m['remap'][k];assert j<m['bones']
  if t==0:local[:,j,:3,:3]=Rotation.from_quat(v).as_matrix()
  if t==1:local[:,j,:3,3]=v[:,:3]
  if t==2:goals[j]=v[:,:3]
 for j,x in goals.items():local[:,j,:3,:3]*=x[:,None,:]
 for j,item in enumerate(m['bone_list']):
  if item['parent']!=255:local[:,j]=local[:,item['parent']]@local[:,j]
 return local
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
