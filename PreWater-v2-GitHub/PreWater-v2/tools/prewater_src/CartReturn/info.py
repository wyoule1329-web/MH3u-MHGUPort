from v4 import *
from collections import Counter
patch=zipfile.ZipFile(UPDATE)
def v4(n):return patch.read(ROOT+n) if ROOT+n in patch.NameToInfo else v3(n)
def path(i):return NX+f'loc/arc/stage/map_com/m{i:02}.arc'
def rows(i):return arc(v4(path(i)) if i>=28 else (gu/path(i)[len(NX):]).read_bytes())
def sections(b):
 at=24
 for fmt in ['I3fHHff','I3fBBHff','I3fBBH']:
  count=f.u(b,at);at+=4
  yield [struct.unpack_from('<'+fmt,b,at+struct.calcsize('<'+fmt)*i)for i in range(count)]
  at+=count*struct.calcsize('<'+fmt)
 yield b[at:]
def info(i):return next(b for n,t,b in rows(i)if t==0x65375d5 and 'a00' in n)
if __name__=='__main__':
 for i in [5,8,28,30,32,34,38,39,40,42]:
  b=info(i)
  u,e,a,tail=sections(b)
  print(i,'SIS',len(b),[tuple(round(t)for t in x[1:4])for x in u],struct.unpack_from('<3fI',b,8),'arrivals', [tuple(round(t)for t in x[1:]) for x in a],'tail',len(tail),tail[:16].hex())
 for i in (5,):
  groups={}
  for n,t,d in rows(i):
   if t not in groups:groups[t]=(n,d[:4],len(d))
  for t,(n,k,l)in groups.items():print(hex(t),n,k,l)
