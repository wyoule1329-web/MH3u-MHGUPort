import numpy as np
from pathlib import Path
b=Path('scratch/3u.elf').read_bytes()
data=np.frombuffer(b,np.uint8)
for stride in [1,2,4,8,12,16,20,24,28,32,36,40,44,48,52,56,60,64]:
 for start in [56,55,57,22,21,23]:
  seq=[start,start+1,start+2,start+3] if start>40 else [start,start+1,start-1]
  a=1+stride*(len(seq)-1)
  idx=np.flatnonzero(data[:len(b)-a+1]==start)
  for k,v in enumerate(seq[1:],1):
   idx=idx[data[idx+k*stride]==v]
  for i in idx:
   if i<10000000:continue
   x=i-stride*(62 if start>40 else 1)
   l=data[x:x+stride*76:stride]
   if sum(l<85)>=69 and len(set(l))>24:print(stride,hex(x),l[:11],l[58:76])
