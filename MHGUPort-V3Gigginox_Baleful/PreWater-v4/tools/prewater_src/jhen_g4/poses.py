from nxmodel import *
from scipy.spatial.transform import Rotation
def coords(m,d,o,e):
 n=m['bones']
 local=np.array(m['local']).reshape(-1,4,4).transpose(0,2,1).copy()
 base,c,frames,l=up(e+'4I',d,o)
 goals={}
 for j in range(c):
  p=base+j*36
  h=up(e+'I',d,p)[0];k=h>>24;t=h>>8&255
  if k==255 or m['remap'][k]==255:continue
  index=m['remap'][k]
  a=up(e+'4f',d,p+16)
  if t==0:local[index,:3,:3]=Rotation.from_quat(a).as_matrix()
  elif t==1:local[index,:3,3]=a[:3]
  elif t==2:goals[index]=a[:3]
 for j,x in goals.items():local[j,:3,:3]*=x
 for j,item in enumerate(m['bone_list']):
  if item['parent']!=255:local[j]=local[item['parent']]@local[j]
 return local
