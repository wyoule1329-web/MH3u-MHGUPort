from seventh import *
import compare
with zipfile.ZipFile('Coastal-Volcano-v7/build/'+UPDATE) as z:
 a=compare.load(4,z.read(ROOT+ROOM))
 r={k:compare.load(4,z.read(ROOT+SHARED),key=outcrops.key(k),origin=v)for k,v in outcrops.BASE.items()}
 im=Image.new('RGB',(1280,4*360))
 for i,(p,y,t,j) in enumerate([((-815,440,-140),39,-.17,1),((-815,560,280),32,-.04,2),((1820,650,2950),304,-.06,2),((800,340,410),336,-.125,1)]):
  for k,meshes in enumerate([a+r[1]+r[2],a+r[3-j]]):
   pic=compare.render(meshes,p,y,t,(640,360))
   im.paste(pic,(k*640,i*360))
 im.resize((960,1080)).save('scratch/cv7/vis.jpg',quality=90)
