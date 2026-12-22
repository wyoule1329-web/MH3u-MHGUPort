from seventh import *
import compare
with zipfile.ZipFile('Coastal-Volcano-v7/build/'+UPDATE) as z:
 a=compare.load(4,z.read(ROOT+ROOM))
 r={k:compare.load(4,z.read(ROOT+SHARED),key=outcrops.key(k),origin=v)for k,v in outcrops.BASE.items()}
 im=Image.new('RGB',(1280,4*360))
 for i,(p,y,t,j) in enumerate([((3410,810,3110),309,-.112,2),((2800,705,3100),307,-.1,2),((2150,775,3420),318,-.115,2),((2920,690,2420),299,-.08,2)]):
  for k,meshes in enumerate([a+r[1]+r[2],a+r[3-j]]):
   pic=compare.render(meshes,p,y,t,(640,360))
   im.paste(pic,(k*640,i*360))
 im.resize((960,1080)).save('scratch/cv7/both.jpg',quality=90)
