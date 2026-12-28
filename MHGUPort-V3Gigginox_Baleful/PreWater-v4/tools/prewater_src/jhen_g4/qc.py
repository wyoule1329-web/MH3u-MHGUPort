from poses import *
from ref import tools_tex as tex
import ctypes,subprocess,gx
def render(m,texture,bank=None,slot=1,angle=24,sz=360,flip=False,broken=False,tilt=0):
 if bank is not None:
  d=bank;o=clips(d,'<')[slot];pose=coords(m,d,o,'<')
  mats=pose@np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
 tris=[];vertices=[]
 for x in m['mesh_list']:
  if x['drawMode'] in (0,0x20,0xe4c0) or (m['bones']==45 and x['group'] in ((1,2) if broken else (1,3))):continue
  st=x['stride'];start=x['vertexStart'];z=np.frombuffer(m['vb'],'u1',count=st*x['numVertices'],offset=x['streamOff']+start*st).reshape(-1,st)
  assert st==28
  a=z[:,:6].copy().view('<i2').astype(float)/32767
  uv=z[:,20:24].copy().view('<f2').astype(float)
  if flip:uv[:,1]=1-uv[:,1]
  if bank is None:v=a
  else:
   ww=np.column_stack([z[:,6:8].copy().view('<i2')/32767,z[:,24:28].copy().view('<f2')])
   ww=np.column_stack([ww,1-ww.sum(1)])
   v=np.einsum('nmij,nj,nm->ni',mats[z[:,16:20]],np.column_stack([a,np.ones(len(a))]),ww)[:,:3]
  inds=np.array(list(model.strip_triangles(m['ib'],x['indexStart'],x['numIndices'])))-start
  layer=({0:0,2:1,5:2}[x['material']] if isinstance(texture,np.ndarray) else 0)
  tris.append(np.column_stack([v,uv,np.full(len(v),layer)])[inds.reshape(-1)])
 p=np.concatenate(tris).astype('f')
 p[:,:3]=p[:,:3]@Rotation.from_euler('y',angle,degrees=True).as_matrix()
 p[:,:3]=p[:,:3]@Rotation.from_euler('x',tilt,degrees=True).as_matrix()
 p[:,1]*=-1
 p[:,:3]-=(p[:,:3].max(0)+p[:,:3].min(0))/2
 p[:,:3]*=(sz*.92)/np.ptp(p[:,:2],axis=0).max()
 p[:,:2]+=sz/2
 img=np.empty((sz,sz,3),'u1');img[:]=[248,246,239]
 texels=np.ascontiguousarray(texture if isinstance(texture,np.ndarray) else tex.decode(texture));h,w=texels.shape[-3:-1]
 ctypes.CDLL('./raster.so').draw(ctypes.c_void_p(p.ctypes.data),len(p),ctypes.c_void_p(texels.ctypes.data),w,h,ctypes.c_void_p(img.ctypes.data),sz,sz)
 return img
def output(f,d):P(f).write_bytes(('P6\n%d %d\n255\n'%(d.shape[1],d.shape[0])).encode()+d.tobytes())
