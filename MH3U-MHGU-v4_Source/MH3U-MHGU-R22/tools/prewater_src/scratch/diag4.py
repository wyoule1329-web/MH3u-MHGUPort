from check4 import *
from PIL import Image
def diagnostics():
 for tag,raw in [('luc',read(em)),('gu',Path('scratch/gu/nativeNX/arc/enemy/em037_00.arc').read_bytes())]:
  b=next(b for n,t,b in arc(raw) if n.endswith('/mod/em037_00_BM'))
  a=tex.decode(b)
  print(tag,a.shape)
  Image.fromarray(a[:,:,:3]).resize((512,512)).save('scratch/col'+tag+'.png')
 for i in [34,38,30,32]:
  entries=list(arc(read('arc/stage/m%02dd/a00.arc'%i)))
  images=[]
  for n,t,d in entries:
   if t!=tower.TEX:continue
   if 'canp' in n or 'camp' in n or i==38 and any(k in n for k in ('-t-','can','box','tent')):
    images.append(Image.fromarray(tex.decode(d)[:,:,:3]).resize((120,120)))
    print(n.split('/')[-1],end=' ')
  print()
  if images:
   o=Image.new('RGB',(min(6,len(images))*120,120*((len(images)+5)//6)))
   for j,im in enumerate(images):o.paste(im,(120*(j%6),120*(j//6)))
   o.save('scratch/can%d.png'%i)
if __name__=='__main__':diagnostics()
