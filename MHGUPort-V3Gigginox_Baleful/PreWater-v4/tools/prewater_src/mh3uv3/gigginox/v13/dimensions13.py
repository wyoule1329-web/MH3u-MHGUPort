"""Optional evaluation of the two hatch motions and the live Giggi mesh."""
from pathlib import Path
import argparse
from arcpack import read
from build13 import get
from brood13 import BOSS,B12,GIGGI,G12,SCALE
from scipy.spatial.distance import pdist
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
def points(m,src,d,i,f):
 mat=world(m,d,i,np.arange(f))
 return (mat[:,:,:3,:].transpose(0,2,1,3).reshape(-1,4*m['bones'])@src).reshape(f,3,-1)

if __name__ == '__main__':
    if not __debug__:raise SystemExit('Enable assertions for this test')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--v12',type=Path,required=True)
    parser.add_argument('--v11',type=Path)
    a=parser.parse_args()
    R=read(get(a.v12,BOSS,B12))[1]
    Z=read(get(a.v11 or a.v12,GIGGI,G12))[1]
    assert abs(up('<f',R[654][2],21)[0]-.70)<1e-6
    m=tm.parse(R[6][2])
    vv=np.frombuffer(m['vb'],'u1').reshape(-1,28)
    v=vertices(m)
    sizes=[]
    for bank,slot,trigger,count,steady in [(2,12,180,188,165),(4,1,222,230,205)]:
     d=R[8+bank][2]
     h=clips(d,'<')[slot]
     _,_,n,loop=up('<4I',d,h)
     assert trigger<loop
     fv=points(m,v,d,slot,n)
     for b in (50,54,58):
      select=vv[:,16]==b
      assert select.sum()==356
      p=fv[:,:,select]*.7
      active=np.where(np.ptp(p,axis=2).max(1)>5)[0]
      assert active[-1]+1==count and trigger in active
      dim=pdist(p[steady].T).max()
      sizes.append(dim)
      print(f'PASS Motion 0x{bank:01x}{slot:02x}, bone {b}, visible frames {active[0]} through {active[-1]}, call at {trigger}, full length {dim:.2f} units.')
    z=tm.parse(Z[2][2])
    pts=points(z,vertices(z),Z[4][2],1,25)[:,:,:356]*SCALE
    s=np.median([pdist(a.T).max() for a in pts])
    assert min(sizes)<=s<=max(sizes)
    print(f'PASS Median posed Giggi length {s:.2f} across the first 25 frames of movement clip 1 at scale {SCALE}.')
