"""Offline model inspector for the new archives. Diffuse textures only."""
from look import *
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
def subject(i,j,t):
 d=pose(rr[8+i][2],j,t)
 return [packgeom(m,rr[n][2],coords(m,d,clips(d,'<')[j],'<'),'actor',x)for x,n in enumerate([3,0])]
if __name__=='__main__':
 draw('hunter',subject(0,1,.4),(42,9,0),1200,510)
 for g in 'mf':
  for n in [563,564]:
   a=sum([gear(f,'armor')for f in sorted((ROOT/f'arc/player/com/{g}/{n}').glob('*.arc'))],[])
   draw(g+str(n),a,(-10,3,0),380,580)
 for a,f in enumerate(sorted(ROOT.rglob('weapon/*/*.arc'))):
  p=gear(f,'wp')
  ang=[(75,0,15),(80,0,15),(90,5,15),(90,10,82),(85,10,76),(90,16,82)][a]
  draw('w'+str(a),p[:1],ang,460,230)
