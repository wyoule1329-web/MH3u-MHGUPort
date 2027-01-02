from fields import *
from port import arc
import scene,mod,sbc,tower,gusdl as gs,sdl,waypoint,lanes
from collections import Counter
z=zipfile.ZipFile('CoastalVolcanoV6.zip')
read=lambda n:z.read(ROOT+NX+n)
shared='arc/stage/m42d/m42d.arc'
room='arc/stage/m42d/a04.arc'
com='loc/arc/stage/map_com/m42.arc'
def bounds(x):return '/'.join(' '.join(str(round(t)) for t in v)for v in [x.min(0),x.max(0)])
if __name__=='__main__':
 for w in [0,1]:
  t,i,g=geom(4,w)
  print('wall',w)
  for j,a in enumerate(g):
   v=t[i==j].reshape(-1,3)
   if len(v):print(j,len(v)//3,*(hex(b) for b in a[:5]),bounds(v))
 for a in [None,4]:
  print(a,[(n.split('/')[-1],hex(t),len(b))for n,t,b in stage(a) if t in (tower.MOD,gs.T_SDL,0x2dd067f) and ('-k' in n or '/k' in n or a==4)])
 print('positions',[(n.rsplit('/',1)[-1],r[0].get('mInitPos',r[0].get('mPos')))for n,r in sdl.placements(4).items() if '/k' in n or '-k' in n])
 print('shared',[(n,hex(t))for n,t,b in arc(read(shared))if t==gs.T_SDL or t==tower.MOD][:18])
 print('kod',[(n,len(d))for n,t,d in arc(read(com))if t==0x2dd067f])
