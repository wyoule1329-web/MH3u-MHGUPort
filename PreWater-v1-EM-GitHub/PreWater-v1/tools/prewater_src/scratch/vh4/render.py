from campmesh import *
from PIL import Image
def grid(ms,out):
 im=Image.new('RGB',(1100,803))
 for j,(p,y,pi) in enumerate([((-475,205,-52),88,-.29),((-985,212,125),278,-.27),((-590,385,55),30,-.25),((-583,249,204),139,-.17)]):
  im.paste(compare.render(ms,p,y,pi,(550,300)),(j%2*550,j//2*300))
 for j,num in enumerate([56,66,21]):
  key=raw[num][2]
  b=next(d for n,t,d in stage(0)if n==key and t==TEX)
  a=cafe_tex(b)
  print(num,b[13],a.shape,a[:,:,3].min(),a[:,:,3].max())
  pic=Image.fromarray(a);pic.thumbnail((336,200))
  im.paste(pic,(j*360,600))
 im.save(out)
if __name__=='__main__':grid(compare.load(0,v3(CAMP)),'scratch/vh4/render.png')
