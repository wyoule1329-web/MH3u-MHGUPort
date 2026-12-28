import collections as C
from motion import *
import numpy as np
def unpack(d,h):
 t=d[h];size,ptr=up('<II',d,h+8);bd=up('<I',d,h+32)[0]
 start=np.array(up('<4f',d,h+16))
 if t in [1,2]:return [0],np.array([start])
 if bd:mul=np.array(up('<4f',d,bd));add=np.array(up('<4f',d,bd+16))
 time=[];vals=[]
 for delta,val in keys(t,d[ptr:ptr+size]):
  time.append(delta)
  if t==6:
   x=[(val>>(14*i))&16383 for i in [3,2,1,0]]
   vals.append(np.array([v-16384 if v>=8192 else v for v in x])/4096);continue
  channels={4:(16,16,16),5:(8,8,8),7:(7,7,7,7),11:(14,0,0,14),12:(0,14,0,14),13:(0,0,14,14)}[t]
  ratio=np.zeros(4)
  for idx,w in enumerate(channels):
   if not w:continue
   ratio[idx]=(val&((1<<w)-1))/((1<<w)-1);val>>=w
  if t==7:ratio=ratio[::-1]
  vals.append(ratio*mul+add)
 return time,np.array(vals)
