from compare import *
from fields import *
import scene
a=3
ms=load(a,Path(f'scratch/cv/cache/a{a:02}.arc').read_bytes())
pts=np.array([to for u,d,var,flag,p,r,h,to,yaw in routes(ELF.read_bytes()) if d==a])
x,y,z=pts[0];dx,_,dz=pts.mean(0)-pts[0]
yaw=np.degrees(np.arctan2(dx,-dz))
pos=[x,y+260,z]
def show(mm):return render(mm,pos,yaw,-.13,(640,360))
def batch():
 im=Image.new('RGB',(1280,720))
 for j,(x,z) in enumerate([(7600,4650),(5000,3000),(3000,2200),(0,0)]):
  msh=[]
  for _,nm,path,bl,p,no,uv,c,ix in scene.cafe_meshes(3,True):
   ref=np.array([x,0,z])
   m=next((m for m in ms if m[4]==nm),None)
   if m is None:continue
   q=p-ref
   r=np.linalg.norm(q,axis=1)
   far=r>9500
   q[far]*=((9500+6000*(1-np.exp(-(r[far]-9500)/12500)))/r[far])[:,None]
   if 'sora' in path or 'b35' in path:continue
   q+=ref
   buff=ctx.buffer(np.concatenate([q,uv,c.astype(float)/255],axis=1)[ix].astype('f4').tobytes())
   va=ctx.vertex_array(pr,[(buff,'3f 2f 4f','x','t','c')])
   msh.append((int(bl),m[1],va,q.mean(0),nm,m[5],m[6]))
  im.paste(show(msh+[j for j in ms if 'AshSky' in j[4]]),(j%2*640,j//2*360))
 im.save('scratch/cv/var.png')
batch()
