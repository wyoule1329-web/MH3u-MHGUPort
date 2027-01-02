from angle import *
from terrain import layers
ms=compare.load(0,Path('scratch/cv3/test/a00.arc').read_bytes())
tx=sorted(set(r[2] for r in layers(0)[0]))
def key(e):return tx[int(e[5].split('_')[-2])].split('/')[-1].replace('m05a00d-t-','').removesuffix('_BM')
for j,e in enumerate(ms):
 if key(e) in ('kazan','m05a00d-b06','enkeijimen','sora','kazanjimen_b','kazanjimen_a','umi','kazan-enkei2_b','kazan-enkei2_a'):print(j,key(e),e[4])
def report():
 im=Image.new('RGB',(900,810))
 for i,skip in enumerate([[],['enkeijimen'],['kazan-enkei2_b','kazan-enkei2_a'],['m05a00d-b06','mori4'],['kazanjimen_a','kazanjimen_b']]):
  sub=[e for e in ms if key(e) not in skip]
  for j,(pos,yaw,pi) in enumerate([((-580,330,55),94,-.24),((-580,335,410),35,-.28),((-580,335,410),338,-.04)]):
   im.paste(compare.render(sub,pos,yaw,pi,(300,162)),(j*300,i*162))
 im.save('scratch/cv3/campfilter.png')
report()
