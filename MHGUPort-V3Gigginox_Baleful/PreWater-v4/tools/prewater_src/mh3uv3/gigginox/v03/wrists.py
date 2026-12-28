"""Limit ground penetration by the folded wing tips in the two sleep transitions."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
def settle(m,tracks,n,tail=False):
 from keyeval import unpack
 from motion import sample,put,pack_into,quantize
 from armorcheck import arrays
 L=np.tile(np.array(m['local']).reshape(-1,4,4).transpose(0,2,1),(n,1,1,1))
 inv=np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
 rot={};scales={}
 for i,(head,bounds,keys) in enumerate(tracks):
  if head[3]==255:continue
  j=m['remap'][head[3]]
  d=bytearray(head)
  if bounds:pack_into('<I',d,32,put(d,bounds))
  if keys:pack_into('<II',d,8,len(keys),put(d,keys))
  dt,x=unpack(d,0)
  v=sample(dt,x,np.arange(n),head[1]==0)
  if head[1]==0:
   L[:,j,:3,:3]=Rotation.from_quat(v).as_matrix()
   rot[j]=i
  elif head[1]==1:L[:,j,:3,3]=v[:,:3]
  elif head[1]==2:scales[j]=v[:,:3]
 W=L.copy()
 for j,x in scales.items():W[:,j,:3,:3]*=x[:,None,:]
 for j,item in enumerate(m['bone_list']):
  if item['parent']!=255:W[:,j]=W[:,item['parent']]@W[:,j]
 for wrist in ((36,) if tail else (6,14)):
  points=[]
  for z in m['mesh_list']:
   if z['stride']!=28 or z['group'] in (3,4,8,9,13,14,100,5,10,15,16,101):continue
   p,idx,wt=arrays(m,z)
   for b in (range(36,42) if tail else (wrist,wrist+1)):
    pick=idx[np.arange(len(p)),wt.argmax(1)]==b
    if not pick.any():continue
    v=np.column_stack((p[pick],np.ones(pick.sum())))
    points.append((W[:,b]@inv[b]@v.T)[:,:3].transpose(0,2,1))
  tip=np.concatenate(points,axis=1)
  # Pitch the wrist or tail about the horizontal tangent at the lowest vertex.
  # Filter the rotation vector so contact switching does not cause jitter.
  bottom=tip[np.arange(n),tip[:,:,1].argmin(axis=1)]
  radius=bottom-W[:,wrist,:3,3]
  norm=np.maximum(np.linalg.norm(radius,axis=1),1.)
  axis=np.cross(radius,[0.,1.,0.])
  axis/=np.maximum(np.linalg.norm(axis,axis=1,keepdims=True),1.)
  target=np.maximum(-38.-bottom[:,1],0)+radius[:,1]
  theta=np.arcsin(np.clip(target/norm,-1,1))-np.arcsin(np.clip(radius[:,1]/norm,-1,1))
  turn=gaussian_filter1d(axis*theta[:,None],1.7,axis=0)
  turn[[0,-1]]=0
  parent=Rotation.from_matrix(W[:,m['bone_list'][wrist]['parent'],:3,:3].copy())
  q=(parent.inv()*Rotation.from_rotvec(turn)*parent*Rotation.from_matrix(L[:,wrist,:3,:3].copy())).as_quat()
  q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1.,1.))[:,None]
  i=rot[wrist];tracks[i]=quantize(tracks[i][0],q,n,0,True)
