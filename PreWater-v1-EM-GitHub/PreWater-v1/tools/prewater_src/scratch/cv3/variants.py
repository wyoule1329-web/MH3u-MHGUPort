from uro import *
import collections
def readsets(b):
 es=np.frombuffer(b,'<u4',4*struct.unpack_from('<H',b,16)[0],48).reshape(-1,4)
 for i,(e,u,k,p) in enumerate(es):
  head,unit,ref=[int(o>>8)+48 for o in (e,u,p)]
  flag=struct.unpack_from('<I',b,head+4)[0]
  col=b[unit+72:unit+76].hex()
  tx=re.findall(rb'effect\\base\\([A-Za-z0-9_]+)',b[ref:ref+100])
  yield i,flag,col,(tx[0].decode() if tx else '-')
for n,t,b in rows:
 if n.endswith(('202_006','202_001','202_004')):
  l=collections.defaultdict(list)
  for i,flag,col,tx in readsets(b):l[hex(flag)].append((i,col,tx))
  for k,data in l.items():print(n[-3:],k,' '.join(f'{i}:{c}-{x[:9]}' for i,c,x in data)[:165])
