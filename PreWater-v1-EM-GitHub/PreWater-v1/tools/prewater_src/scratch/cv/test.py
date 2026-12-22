from explore import *
import scene,gather
import traceback
for a in range(11):
 try:
  rs=list(scene.cafe_meshes(a))
  imgs={n for n,t,b in stage(a) if t==scene.TEX}
  print(a,len(rs),sum(len(r[4]) for r in rs),set(r[2] for r in rs)-imgs,len(geom(a)[0]),len(geom(a,True)[0]))
 except Exception as ex:
  print(a,repr(ex),traceback.format_exc().splitlines()[-3:-1])
print(len(gather.loot(ELF.read_bytes())),len(gather.spots()))
