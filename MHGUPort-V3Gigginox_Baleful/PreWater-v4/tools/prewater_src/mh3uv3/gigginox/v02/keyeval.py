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
def readout(rows):
 differences=C.defaultdict(list);errors=C.defaultdict(list)
 for k,d in lm(rows):
  for o in clips(d,'<'):
   if not o:continue
   p,n,f,l=up('<4I',d,o)
   for h in range(p,p+36*n,36):
    t=d[h]
    if t not in (4,5,6,7,11,12):continue
    dt,val=unpack(d,h)
    ref=np.array(up('<4f',d,h+16))
    diff=np.abs(ref-val[0])
    if t in (4,5):diff=diff[:3]
    else: errors[t].append(abs(np.linalg.norm(val,axis=1)-1).max())
    differences[t].append(diff)
 for t,l in differences.items():
  print(t,len(l),np.round(np.mean(l,axis=0),4),np.round(np.max(l,axis=0),3),round(max(errors[t] or [0]),4))
if __name__=='__main__':
 for r in [ku,read(P('Patch/romfs/nativeNX/arc/enemy/em008_12.arc').read_bytes())[1]]:readout(r)
