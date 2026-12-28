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
import ctypes
from struct import pack_into
from basegear import ROOT,tex
def output(f,d):P(f).write_bytes(('P6\n%d %d\n255\n'%(d.shape[1],d.shape[0])).encode()+d.tobytes())
def keyfmt(t):
 return {4:(2,8,16),5:(1,4,8),6:(8,8,8),7:(4,4,4),11:(4,4,4),12:(4,4,4),13:(4,4,4)}[t]
def keys(t,x):
 _,size,bits=keyfmt(t)
 assert len(x)%size==0
 for p in range(0,len(x),size):
  val=int.from_bytes(x[p:p+size],'little')
  yield divmod(val,1<<(size*8-bits))
def sample(dt,x,at,rotation):
 t=np.cumsum(dt)-dt
 if rotation:
  norm=np.linalg.norm(x,axis=1)
  assert abs(norm-1).max()<.003
  x=x/norm[:,None]
  x[1:]*=np.cumprod(np.where((x[1:]*x[:-1]).sum(1)<0,-1.,1.))[:,None]
 y=np.column_stack([np.interp(at,t,z) for z in x.T])
 if rotation:y/=np.linalg.norm(y,axis=1)[:,None]
 return y
def unpack(d,h):
 t=d[h];size,ptr=up('<II',d,h+8);bd=up('<I',d,h+32)[0]
 start=np.array(up('<4f',d,h+16))
 if t in [1,2]:return [0],np.array([start])
 if bd:mul=np.array(up('<4f',d,bd));add=np.array(up('<4f',d,bd+16))
 time=[];vals=[]
 for delta,val in keys(t,d[ptr:ptr+size]):
  time.append(delta)
  if t==6:
   x=[(val>>(14*i))&16383 for i in [3,2,1,0]]
   vals.append(np.array([v-16384 if v>=8192 else v for v in x])/4096);continue
  channels={4:(16,16,16),5:(8,8,8),7:(7,7,7,7),11:(14,0,0,14),12:(0,14,0,14),13:(0,0,14,14)}[t]
  ratio=np.zeros(4)
  for idx,w in enumerate(channels):
   if not w:continue
   ratio[idx]=(val&((1<<w)-1))/((1<<w)-1);val>>=w
  if t==7:ratio=ratio[::-1]
  vals.append(ratio*mul+add)
 return time,np.array(vals)
ARC="arc/enemy/em003_13.arc"
def pose(bank,slot,frame):
 h=clips(bank,'<')[slot];r,n,f,l=up('<4I',bank,h);z=bytearray(bank)
 for i in range(r,r+36*n,36):
  if bank[i+3]==255 or bank[i] in (1,2):continue
  dt,x=unpack(bank,i)
  vec=sample(dt,x,[min(f-1,int(frame*f))],bank[i+1]==0)[0]
  pack_into('<4f',z,i+16,*vec)
 return z
rr=read((ROOT/ARC).read_bytes())[1];m=tm.parse(rr[6][2])
from armorcheck import arrays,pose as stance,bend
import regear
def packgeom(m,texture,matrices=None,kind='',slot=0):
 texels=tex.decode(texture).copy()
 if slot==0:texels[:,:,3]=255
 tris=[]
 for x in m['mesh_list']:
  if x['drawMode']in(0,0x20,0xe4c0)or not x['visible'] or x['stride']!=28:continue
  if kind=='actor' and x['group'] in(3,4,8,9,13,14,100):continue
  if kind=='actor' and ((x['material']==0)!=(slot==1)):continue
  start=x['vertexStart']
  p,idx,wt=arrays(m,x)
  if kind=='armor':v=bend(m,matrices,p,idx,wt)
  else:
   mats=matrices if kind=='actor' else regear.transforms(m)
   mats=mats@np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
   v=np.einsum('nmij,nj,nm->ni',mats[idx],np.column_stack([p,np.ones(len(p))]),wt)[:,:3]
  s=x['streamOff']+start*28
  verts=np.frombuffer(m['vb'],'u1',x['numVertices']*28,s).reshape(-1,28)
  uv=verts[:,20:24].copy().view('<f2').astype(float)
  inds=np.array(list(model.strip_triangles(m['ib'],x['indexStart'],x['numIndices'])))-start
  tris.append(np.column_stack([v,uv])[inds.reshape(-1)])
 return np.concatenate(tris).astype('f'),np.ascontiguousarray(texels)
def draw(name,shapes,angles,width,height):
 rot=Rotation.from_euler('yxz',angles,degrees=True).as_matrix()
 for p,_ in shapes:
  p[:,:3]=p[:,:3]@rot
  p[:,1]*=-1
 g=np.concatenate([s[0][:,:3] for s in shapes])
 center=(g.max(0)+g.min(0))/2
 scale=.93*min(np.array([width,height])/np.ptp(g[:,:2],axis=0))
 dest=np.empty((height,width,3),'u1');dest[:]=[248,246,239]
 dep=np.full((height,width),-1e20,'f')
 for p,img in shapes:
  p[:,:3]=(p[:,:3]-center)*scale
  p[:,:2]+=[width/2,height/2]
  h,w=img.shape[:2]
  ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
  ctypes.CDLL('./inspector.so').paint(ptr(p),len(p),ptr(img),w,h,ptr(dest),width,height,ptr(dep))
 output(name+'.ppm',dest)
def gear(f,kind):
 rs=read(f.read_bytes())[1]
 texture=next(d for k,t,d in rs if t==T and 'common' not in k and k.endswith('_BM'))
 return [packgeom(m,texture,stance(m,1) if kind=='armor' else None,kind)for k,t,d in rs if t==M for m in [tm.parse(d)]]
if __name__=='__main__':
 for j,n in enumerate([3,0]):
  d=pose(rr[8][2],1,.4)
  draw(['calm','rage'][j],[packgeom(m,rr[n][2],coords(m,d,clips(d,'<')[1],'<'),'actor',0)],(47,10,0),800,350)
 for gender in 'mf':
  for n in [565,566]:
   group=sum([gear(f,'armor') for f in sorted((ROOT/f'arc/player/com/{gender}/{n}').glob('*.arc'))],[])
   draw(gender+str(n),group,(-10,3,0),304,472)
 for i,f in enumerate(sorted(ROOT.glob('arc/weapon/*/*.arc'))):
  obj=gear(f,'wp')
  ang=[(90,5,15),(90,10,82),(85,10,76),(90,16,82)][i]
  draw('w'+str(i),obj[:1],ang,420,235)
