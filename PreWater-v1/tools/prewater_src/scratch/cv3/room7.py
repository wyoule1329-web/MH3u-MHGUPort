from inspectstage import *
import terrain
for j,r in enumerate(terrain.layers(7)[0]):
 _,nm,k,bl,p,n,uv,c,ix=r
 name=k.split('/')[-1].replace('m05a07d-t-','').removesuffix('_BM')
 if len(p)>275 or name in ('b35','00_m'):
  print(j,name,nm[8:],len(p),c.mean(0).astype(int),(p.min(0)/100).round(1),(p.max(0)/100).round(1))
from PIL import ImageDraw
im=Image.new('RGB',(840,410))
for i,(n,t,b) in enumerate([(n,t,b) for n,t,b in stage(7) if t==TEX and b[13] in (11,12)]):
 p=cafe_tex(b);k=n.split('/')[-1].replace('m05a07d-t-','').removesuffix('_BM')
 x=i%6*140;y=i//6*100
 im.paste(Image.fromarray(p).convert('RGB').resize((138,80)),(x,y));ImageDraw.Draw(im).text((x+4,y+80),k,font_size=12)
im.save('scratch/cv3/seven.png')
