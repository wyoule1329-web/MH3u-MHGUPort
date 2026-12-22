from find import *
from port import arc
from collections import Counter
gu=Path('scratch/sp5/gu/nativeNX/loc/arc/quest')
def rows(q):
 p=gu/f'q{q:07}.arc'
 return list(arc(p.read_bytes() if p.exists() else read(f'loc/arc/quest/q{q:07}.arc')))
def ext(r):return next(b for n,t,b in r if 'loc/quest/questData/' in n)
if __name__=='__main__':
 for q in sorted(gu.glob('q*.arc')):
  r=list(arc(q.read_bytes()));d=ext(r)
  name=next(b for n,t,b in r if n.startswith('eng/quest/questData/'))[58:].split(b'\0')[0].decode()
  if 'Harvest Tour' in name:print(q.stem,name,d[20],d[214:224].hex(),d[204:214].hex(),d[29:40].hex())
 print('V4',ext(arc(zipfile.ZipFile('CoastalVolcanoV4.zip').read(ROOT+NX+'loc/arc/quest/q0011197.arc')))[214:224].hex())
 for q in (11256,11357,11410,11303,11402,11202,11260,11419,11397,11418,11421,11297,11407,11466):
  r=rows(q);d=ext(r)
  print(q,struct.unpack_from('<H',d,32)[0],d[100:113].hex(),d[214:219].hex(),[n.split('/')[-1] for n,t,b in r if '/rem/' in n][:6])
