from fields import *
import sdl
from collections import Counter
from tower import *
for a in range(11):
 poses=sdl.placements(a)
 print('AREA',a,DISPLAY[a],np.round(np.array(centers(ELF.read_bytes())[a])*480/50000+240))
 rows=stage(a);fmt=Counter()
 for k,t,b in rows:
  if t!=MOD or not k.startswith('stage'):continue
  magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',b)
  for i in range(nm):
   m=struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+i*48);fmt[hex(m[6])]+=m[1]
  if not k.endswith(f'/m05a{a:02}d'):
   ps=poses.get(k,[])
   print(k.split('/')[-1],nv,len(ps), ' '.join(str({j:list(map(float,v.round(1))) for j,v in d.items() if (v!=0).any() and j not in ('mScale','mScl')}) for d in ps[:1]))
 print(fmt)
 for w in [0,1]:
  b=sb(a,w)
  if a==9 and not w:
   print(b[:0x145].hex());print('CHVB',b.find(b'CHVB')-28*1861, b.find(b'ocrg'))
