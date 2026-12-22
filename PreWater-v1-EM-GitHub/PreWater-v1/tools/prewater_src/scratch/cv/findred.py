from compare import *
from fields import *
import scene
a=3
ms=load(a,Path(f'scratch/cv/cache/a{a:02}.arc').read_bytes())
pts=np.array([to for u,d,var,flag,p,r,h,to,yaw in routes(ELF.read_bytes()) if d==a])
x,y,z=pts[0];dx,_,dz=pts.mean(0)-pts[0]
yaw=np.degrees(np.arctan2(dx,-dz))
pos=[x,y+260,z]
def show(sub):return render(sub,pos,yaw,-.13,(800,446))
im=show(ms)
im.save('scratch/cv/three.png')
mask=np.asarray(im)[140:179,220:325,:].astype(int)
yy,xx=np.unravel_index(np.argmax(mask[:,:,0]-mask[:,:,1]),mask.shape[:2]);yy+=140;xx+=220
print(xx,yy,im.getpixel((xx,yy)))
for i,m in enumerate(ms):
 rgb=show([m]).getpixel((xx,yy))
 if rgb!=(255,0,255):print(i,m[0],m[4],m[5],rgb)
for i,name in enumerate(sorted(set(m[2] for m in scene.cafe_meshes(a))|{scene.dome()[2]})):print(i,name.split('/')[-1],end=' ')
