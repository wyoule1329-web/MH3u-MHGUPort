from compare import *
from fields import *
import sys
from PIL import ImageDraw
pics=Image.new('RGB',(1200,11*130))
for a in range(COUNT):
 ms=load(a,Path(f'scratch/cv/cache/a{a:02}.arc').read_bytes())
 x,y,z=references(ELF.read_bytes())[a]
 for j in range(6):
  im=render(ms,[x,y+260,z],j*60,-.05,(400,260))
  ImageDraw.Draw(im).text((6,5),str(DISPLAY[a])+' '+str(j*60),fill='white',font_size=22)
  pics.paste(im.resize((200,130)),(j*200,DISPLAY[a]*130))
pics.save('scratch/cv/pics.png')
