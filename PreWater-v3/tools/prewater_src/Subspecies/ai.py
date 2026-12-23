from state import *
import sys,re
sys.path.append('Lucent-v4/src')
import emc,hunt
from functools import lru_cache
@lru_cache(None)
def entries(m):return {n:b for n,t,b in mon(m)}
def one(m,k):return next(b for n,b in entries(m).items()if n.endswith(k))
if __name__=='__main__':
 for m,a,c in [(55,9,'em045_00'),(60,59,'em037_00')]:
  u=hunt.cafe(one(m,'em_cmd00'));v=hunt.cafe(one(a,'em_cmd00'));g=emc.parse(one(c,'cmdtbl'))[1]
  print(m,list(map(len,u)),list(map(len,g)),[(i,j) for i,l in enumerate(u)for j,s in enumerate(l)if j>=len(v[i])or s!=v[i][j]][:50])
  print('Branch',[(i,j)for i,l in enumerate(g)for j,s in enumerate(l) if b'\x92\0'in s][:60])
  print('choice',g[0][0][:130].hex())
  print('choice3u',u[0][0][:130].hex())
  print('8',u[8][0][:110].hex(),g[8][0][:110].hex())
  x=one(m,'em_hitdata00');y=one(a,'em_hitdata00');w=one(c,'attackdata')
  for i in range(16,len(x),32):
   if x[i:i+32]!=y[i:i+32]:print((i-16)//32,x[i:i+32].hex(),y[i:i+32].hex())
  for i in range(16,len(w),32):
   if w[i+12]!=1 or w[i+13:i+18]!=bytes(5)or w[i+24]:print((i-16)//32,w[i:i+32].hex())
  for n,b in entries(c).items():
   if b.startswith(b'HDS\0'):print(n, [b[i:i+32].hex()for i in range(16,len(b),56)])
