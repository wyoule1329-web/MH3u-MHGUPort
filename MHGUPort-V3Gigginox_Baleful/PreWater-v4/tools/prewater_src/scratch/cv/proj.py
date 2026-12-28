from fields import *
import gather,tour,mapui
from PIL import ImageDraw
z,imgs=mapui.images()
im=Image.open('scratch/cv/td_map_m05d_ID.png').resize((960,960))
d=ImageDraw.Draw(im);e=ELF.read_bytes()
for a in range(COUNT):
 fs,rs=[x[a] for x in gather.pop()]
 pts=[struct.unpack_from('<3f',b,4) for b in fs]+[struct.unpack_from('<3f',b) for coords,t in rs for b in coords]+[v[5:8] for v in tour.wildlife().get(a,[])]
 for lst,col in [(pts,'yellow'),([p for u,v,_,_,_,p,_ in paths(e) if v==a],'cyan')]:
  if lst:
   proj=(np.array(lst)[:,::2]+centers(e)[a])*.0096+240
   for x,y in proj:
    x*=960/512;y*=960/512
    d.ellipse((x-3,y-3,x+3,y+3),fill=col,outline='black')
im.save('scratch/cv/proj.png')
