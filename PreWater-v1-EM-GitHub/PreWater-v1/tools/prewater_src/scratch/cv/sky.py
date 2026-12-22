from compare import *
from fields import *
from PIL import ImageDraw
im=Image.new('RGB',(1200,750));out=ImageDraw.Draw(im)
for a in range(4):
 ms=load(a,Path(f'scratch/cv/cache/a{a:02}.arc').read_bytes())
 pos=np.array(next(to for u,d,var,flag,p,r,h,to,yaw in routes(ELF.read_bytes()) if d==a))+[0,270,0]
 for j,flt in enumerate([lambda m:True,lambda m:'Desert' in m[4], lambda m:not m[0],lambda m:m[0] or 'Desert' in m[4]]):
  subset=list(filter(flt,ms));r=render(subset,pos,300 if a==0 else 318,.055,(300,160))
  im.paste(r,(j*300,a*160))
i=0
for a in range(4):
 for n,t,b in stage(a):
  if t==TEX and 'sora' in n:
   img=Image.fromarray(cafe_tex(b)).convert('RGB').resize((120,80));im.paste(img,(120*i,640));out.text((120*i,725),str(a)+n.split('-')[-1]);i+=1
im.save('scratch/cv/sky.png')
