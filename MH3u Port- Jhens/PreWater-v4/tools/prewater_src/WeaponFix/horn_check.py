"""Offline albedo and cutout test on Steel's serialized Hunting Horn.
Orthographic and unlit. Does not emulate MHGU lighting, animation or gameplay.
"""
from validate_weapons import *
HORN=NX+'arc/weapon/w12/158.arc'
def render(raw,angle,height):
 rows=list(arc(raw));(model,d),=select(rows,MOD).items()
 m=mod.parse(d);materials=maskinfo(select(rows,MRL)[model])
 width=round(height*.65)
 out=np.zeros((height,width,4),np.uint8)
 depth=np.full((height,width),-np.inf)
 for mesh in m['mesh_list']:
  if mesh['group']==100 or mesh['fmt']==equip.mod4u2gu.EDGE_FMT:continue
  cut,threshold,maps,w=materials[crc(m['material_names'][mesh['material']])]
  albedo=teximg(select(rows,TEX)[maps[0x371dcdc3]])
  vb=m['offsets']['vb']+mesh['streamOff']+mesh['stride']*mesh['vertexStart']
  p=np.ndarray((mesh['numVertices'],3),'<i2',d,vb,(mesh['stride'],2)).astype(float)/32767
  uv=np.ndarray((len(p),2),'<f2',d,vb+20,(mesh['stride'],2)).astype(float)
  ix=np.frombuffer(m['ib'],'<u2',mesh['numIndices'],mesh['indexStart']*2)
  triangles=ix[ix!=65535].astype(int).reshape(-1,3)-mesh['vertexStart']
  x,y,z=(p-[.144,.225,.5]).T
  X=width*.5+(x*np.cos(angle)+y*np.sin(angle))*height*.93
  Y=height*(.5-z*.93)
  Z=y*np.cos(angle)-x*np.sin(angle)
  for tri in triangles:
   a,b,c=X[tri];u,v,w=Y[tri]
   den=(v-w)*(a-c)+(c-b)*(u-w)
   if abs(den)<1e-7:continue
   j,i=np.mgrid[max(0,int(min(u,v,w))):min(height,int(max(u,v,w))+1),max(0,int(min(a,b,c))):min(width,int(max(a,b,c))+1)]
   t=((v-w)*(i+.5-c)+(c-b)*(j+.5-w))/den
   r=((w-u)*(i+.5-c)+(a-c)*(j+.5-w))/den
   weights=np.stack((t,r,1-t-r),axis=-1)
   dist=weights@Z[tri]
   visible=(weights.min(2)>=0)&(dist>depth[j,i])
   if not visible.any():continue
   uu,vv=np.floor(weights[visible]@uv[tri]*128).astype(int).T%128
   colors=albedo[vv,uu]
   mask=colors[:,3]>threshold if cut else np.ones(len(uu),dtype=bool)
   colors[:,3]=255
   yx=j[visible][mask],i[visible][mask]
   out[yx]=colors[mask];depth[yx]=dist[visible][mask]
 return out
def check(data):
 old=snapshot(HORN)
 for h in (144,448):
  results=[];counts=[]
  for a in [0,1.57,3.14,4.71]:
   before,after=[render(arcfile,a,h)for arcfile in [old,data]]
   assert np.all(before[:,:,3]<=after[:,:,3])
   assert np.ptp(after[:,:,:3])>120
   counts.append(int(np.sum(before[:,:,3]<after[:,:,3])))
   results.append(after)
  assert min(counts)>0
  print('Horn at',h,'pixels, additional opaque silhouette pixels',counts)
 return np.hstack(results)
if __name__=='__main__':
 from weapon_materials import rebuild
 b=rebuild(*next(it for it in weapons()if it[1]==HORN))
 Image.fromarray(check(b)).save('/dev/shm/horn-test.png')
