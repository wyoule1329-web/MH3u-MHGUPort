from item3 import *
import numpy as np
b=Path('scratch/3u.elf').read_bytes()
v=np.frombuffer(b,'u1')
for step in [36,40,44,32,48]:
 n=np.arange(0xe00000,0xff0000)
 n=n[(v[n]==9)&(v[n+step]==9)]
 def mat(x):return np.stack([v[x-2*step],v[x-step],v[x],v[x+step]],1)
 n=n[(mat(n+2)[:,2]>55)&(mat(n+2)[:,3]>24)&(mat(n+2)[:,3]<mat(n+2)[:,2])&(v[n+3]==0)&(v[n+4]==0)]
 n=n[(v[n+5]==v[n+step+5])&(v[n+6]==v[n+step+6])&(v[n+12]<4)&(v[n+step+12]<4)]
 n=n[(mat(n+1)[:,2]<5)&(v[n-2*step]<11)&(v[n-step]<11)]
 print(step,len(n),[hex(x-5) for x in n[:12]])
 if step==40:
  for o in n[-10:]:print(hex(o-5),v[o-5:o+13].tolist())
