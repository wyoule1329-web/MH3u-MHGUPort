from ship import *
from particlecheck import pel
for name in ('em085_02','em047_00','em016_00'):
 a=mon(name)
 print(name)
 for n,t,b in a:
  if n.startswith('shell/') and '_ef0' in n:
   print(n[-12:],b[-4:].hex(),b[-24:-16].hex(),end=' ')
 print()
 for n,t,b in a:
  if b[:4]==b'PEL\0':
   print(n, [(i,j,k.split('/')[-1])for (i,j),(k,r)in pel(b) if j in [0,30,31,32,33,34,35,60,61,62,63,90,91,999] or (i==0 and 20<=j<100)][:25])
