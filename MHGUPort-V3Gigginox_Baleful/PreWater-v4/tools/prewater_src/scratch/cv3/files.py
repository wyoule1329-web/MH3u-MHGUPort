from fields import *
from collections import Counter
import sbc
from port import arc
gu=Path('scratch/gu/nativeNX')
def get(st,area=None):
 p=gu/(f'loc/arc/stage/map_com/m{st:02}.arc' if area==None else f'arc/stage/m{st:02}d/'+(f'a{area:02}' if area>=0 else f'm{st:02}d')+'.arc')
 return list(arc(p.read_bytes()))
if __name__=='__main__':
 for st in (5,8):
  for a in (None,-1,7):
   r=get(st,a); print(st,a,len(r))
   for t,ct in Counter(t for _,t,_ in r).items():
    print(hex(t),ct,' '.join(n.split('/')[-1]+':'+str(len(b)) for n,tt,b in r if t==tt)[:70])
