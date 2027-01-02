from paths4 import *
from ref import tools_mod as tm,tools_tex as tex,model
from keyeval import unpack, sample,clips
from scipy.spatial.transform import Rotation
import numpy as np
from zlib import crc32
import ctypes
def getmm(R,gg=False):
 m=tm.parse(R[2 if gg else 6][2]);d=R[1 if gg else 5][2]
 cnt,nt,_,to,off=up('<5I',d,8)
 textures={k:x for k,t,x in R if x[:4]==b'TEX\0'}
 pairs=[textures[d[p+12:p+76].split(b'\0')[0].decode()] for p in range(to,to+76*nt,76)]
 entries={up('<I',d,p+4)[0]:up('<15I',d,p)for p in range(off,off+60*cnt,60)}
 im={};mats={}
 for i,name in enumerate(m['material_names']):
  e=entries[crc32(name.encode())^0xffffffff]
  p=e[13]
  ix,=[up('<I',d,p+12*j+4)[0]for j in range(e[6]&4095)if up('<I',d,p+12*j+8)[0]==0xcd06f371]
  assert 1<=ix<=nt
  im[i]=tex.decode(pairs[ix-1]).copy()
  im[i][:,:,3]=255
  mats[i]=(ix,d[e[14]:e[14]+e[12]])
 return m,im,mats
def state(anim,step):
 n=up('<I',anim)[0]
 for j in range(n):
  k=up('<I',anim,4+4*j)[0]
  frames,flags,c,key,t=up('<5I',anim,k)
  if key==crc32(step.encode())^0xffffffff:
   assert flags>>16==4 and up('<I',anim,c)==(0x6c801214,)
   word,kind,num,_,var=up('<IBBHI',anim,t)
   assert (word,kind,var)==(0x6c801214,17,0x85000801)
   return np.array([up('<I4f',anim,t+12+20*i) for i in range(num)])
 raise ValueError(step)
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
def drawparts(m,mat,broken=False):
 mat=mat@np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
 for z in m['mesh_list']:
  if z['drawMode']in(0,0x20,0xe4c0) or not z['visible'] or z['stride']!=28:continue
  if z['group'] in ((1,2,6,7,11,12,100)if broken else (3,4,8,9,13,14,100)):continue
  start=z['vertexStart']
  v=np.frombuffer(m['vb'],'u1',z['numVertices']*28,z['streamOff']+start*28).reshape(-1,28)
  p=np.column_stack([v[:,:6].copy().view('<i2')/32767,np.ones(len(v))])
  a=np.column_stack([v[:,6:8].copy().view('<i2')/32767,v[:,24:28].copy().view('<f2')])
  wt=np.column_stack([a,1-a.sum(1)])
  xyz=np.einsum('nmij,nj,nm->ni',mat[v[:,16:20]],p,wt)[:,:3]
  uv=v[:,20:24].copy().view('<f2').astype('f')
  idx=np.array(list(model.strip_triangles(m['ib'],z['indexStart'],z['numIndices'])))-start
  assert idx.min()>=0 and idx.max()<z['numVertices']
  yield z['material'],np.column_stack([xyz,uv])[idx.reshape(-1)].astype('f')
def sampleview(R,assets,bank,slot,frame,angle,w=410,h=234,broken=False,rage=False,gig=False):
 m,images,mats=assets
 pose=world(m,R[bank][2],slot,[frame])[0]
 parts=list(drawparts(m,pose,broken))
 rot=Rotation.from_euler('yxz',angle,degrees=True).as_matrix()
 rot[:,1]*=-1
 for i,p in parts:p[:,:3]=p[:,:3]@rot
 g=np.vstack([p[:,:3]for _,p in parts]);center=(g.max(0)+g.min(0))/2
 scale=.93*min(np.array([w,h])/np.ptp(g[:,:2],axis=0))
 ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
 paint=ctypes.CDLL('./inspector.so').paint
 dest=np.empty((h,w,3),'u1');dest[:]=[232,230,223]
 depth=np.full((h,w),-1e20,'f')
 for i,p in parts:
  im=images[i]
  if rage and i==1:
   im=im.copy();im[:,:,:3]=(im[:,:,:3]*state(mats[1][1],'Angry_Repeat')[0,1:4]).astype('u1')
  im=np.ascontiguousarray(im)
  p[:,:3]=(p[:,:3]-center)*scale;p[:,:2]+=[w/2,h/2]
  paint(ptr(p),len(p),ptr(im),im.shape[1],im.shape[0],ptr(dest),w,h,ptr(depth))
 return dest
