from fields import *
from compare import load,render
from PIL import ImageDraw
import sys
all_=Image.new('RGB',(1200,4*223))
for a in range(COUNT):
 ms=load(a,Path(f'scratch/cv/cache/a{a:02}.arc').read_bytes())
 pts=np.array([to for u,d,var,flag,p,r,h,to,yaw in routes(ELF.read_bytes()) if d==a])
 for j,pos in enumerate(pts):
  x,y,z=pos
  dx,_,dz=pts.mean(0)-pos
  yaw=np.degrees(np.arctan2(dx,-dz))
  im=render(ms,[x,y+260,z],yaw,-.13,(800,446))
  im.save(f'scratch/cv/v{DISPLAY[a]}-{j}.jpg',quality=92)
  if j==0:
   ImageDraw.Draw(im).text((10,10),str(DISPLAY[a]),fill='white',font_size=35)
   all_.paste(im.resize((400,223)),(a%3*400,a//3*223))
all_.save('scratch/cv/look.png')
