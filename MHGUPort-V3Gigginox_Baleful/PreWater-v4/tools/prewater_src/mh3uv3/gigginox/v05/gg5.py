"""Fit the Giggi rig, retaining the controller's movement tracks and event times."""
from paths4 import *
from ref import tools_mod as tm
from review import world,drawparts
from keyeval import unpack
from motion import rawtrack,packbank,quantize,clips,sample
import numpy as np
from scipy.ndimage import gaussian_filter1d
def vertices(m):
 v=np.frombuffer(m['vb'],'u1',28*m['mesh_list'][0]['numVertices']).reshape(-1,28)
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
def signal(d,a,f):
 t,x=unpack(d,a)
 return np.tile(x[0],(f,1))if len(t)==1 else sample(t,x,np.arange(f),False)
def make(v,y,l):
 h=bytearray(v);ref=l if l<len(y)else 0
 if np.ptp(y,axis=0).max()<.0001:
  h[0]=1
  wr('<II4fI',h,8,0,0,*y[ref],0)
  return h,b'',b''
 return quantize(h,y,len(y),ref,False)
def changebank(m,src,d,second):
 hs=clips(d,'<');out=bytearray(d[:up('<I',d,min(x for x in hs if x))[0]])
 for i,h in enumerate(hs):
  if not h:continue
  p,n,f,l=up('<4I',d,h)
  if second:
   v=points(m,src,d,i,f)
   low=np.min(v[:,1],axis=1)
   adj=np.clip(1.25-low,0,160)
   adj=np.maximum(gaussian_filter1d(adj,2),adj-.95)
   if l<f-1:
    adj[l]=adj[-1]=max(adj[l],adj[-1])
  rows=[]
  for a in range(p,p+36*n,36):
   v0=rawtrack(d,a);z=v0[0];bone=z[3];typ=z[1]
   if not second and typ==2 and bone!=255:
    y=signal(d,a,f)
    y[:,:3]=np.clip(y[:,:3],.84,1.22)
    v0=make(z,y,l)
   if second and typ==1 and bone in (1,6):
    y=signal(d,a,f);y[:,1]+=adj
    v0=make(z,y,l)
   rows.append(v0)
  packbank(out,h,d,rows)
 return bytes(out)
def fit(Z):
 m=tm.parse(Z[2][2]);src=vertices(m)
 for b in (4,5,6,7):
  d=Z[b][2]
  for second in (False,True):d=changebank(m,src,d,second)
  change(Z,b,d)
 # Raise the outer model scale along with the size of the contact model.
 # Preserve the guest's skeleton and its packed weights.
 d=bytearray(Z[322][2]);assert up('<f',d,21)==(1.,)
 wr('<f',d,21,1.38);change(Z,322,d)
def inspect(Z):
 m=tm.parse(Z[2][2]);src=vertices(m);size=up('<f',Z[322][2],21)[0]
 spans=[];minimum=[];thin=[]
 for b in (4,5,6,7):
  d=Z[b][2]
  for i,h in enumerate(clips(d,'<')):
   if not h:continue
   f=up('<I',d,h+8)[0]
   pts=points(m,src,d,i,f)*size
   dims=np.ptp(pts,axis=2);lo=np.min(pts[:,1,:],axis=1)
   if i in [1,2]and b==4:print(b,i,'median (x,y,z)',np.median(dims,axis=0).round(1),'low',round(lo.min(),2))
   spans.append(dims)
   minimum.append((round(float(lo.min()),1),b,i))
   thin.append((round(float(np.min(dims[:,1])),2),b,i))
 print('Lowest per clip',sorted(minimum)[:5],'thinnest',sorted(thin)[:3])
 return np.vstack(spans),minimum
if __name__=='__main__':
 Z=read((src/gpath).read_bytes())[1]
 inspect(Z);fit(Z);inspect(Z);save(gpath,Z)
