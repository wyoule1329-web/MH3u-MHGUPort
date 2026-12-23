from look import *
import numpy as np
for i in range(12):
 a=st(2,i)
 mods=[(n.split('/')[-1],struct.unpack_from('>I',b,12)[0]) for n,t,b in a if t==0x58a15856 and n.startswith('stage')]
 print(i,mods[:7],len(mods),collections.Counter(b[13] for n,t,b in a if t==0x241f5deb))
for n,t,b in st(2):
 if t==0x51fc779f:
  p,g,na,nb,nc=struct.unpack_from('>HHIII',b,16)
  x=0xa4+28*na
  print(n.split('/')[-1],p,g,na,nb,nc,b[x:x+4],np.frombuffer(b,'>f4',8,32).astype(int))
for path in ('loc/arc/stage/map_com/m32.arc','arc/stage/m32d/a01.arc','arc/stage/m32d/a00.arc'):
 a=list(arc(read(path)))
 print(len(a),collections.Counter(hex(t) for n,t,b in a))
 print(' '.join(n.split('/')[-1]+':'+str(len(b)) for n,t,b in a if t!=0x241f5deb and ('a01' in n or path.startswith('arc/')) )[:580])
