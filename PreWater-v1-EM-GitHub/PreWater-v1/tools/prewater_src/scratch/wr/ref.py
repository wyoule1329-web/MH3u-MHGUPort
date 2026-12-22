from fields import *
from port import arc
from collections import Counter
z=[zipfile.ZipFile(f) for f in ['CoastalVolcanoV7.zip','SandyPlainsV8.zip','Lucent-v5/build/MH3U-Port-Lucent-v5.zip']]
def get(n):
 return next(v.read(ROOT+n) for v in z if ROOT+n in v.namelist())
def read(n):return get(NX+n)
def quest(q):
 p=f'loc/arc/quest/q{q:07}.arc'
 try:b=read(p)
 except StopIteration:b=(Path('scratch/sp5/gu/nativeNX')/p).read_bytes()
 return list(arc(b))
def detail(q):
 rows=quest(q)
 b=next(b for n,t,b in rows if n.startswith('loc/quest/questData/'))
 print(q,'stars',b[18],'map',b[20],'target',struct.unpack_from('<H',b,32)[0],'actor',struct.unpack_from('<H',b,100)[0],rows[0][0],next(b.split(b'\0')[-4]for n,t,b in rows if n.startswith('eng/quest/')))
if __name__=='__main__':
 for q in [11116,11246,11156,11278,11263,11130,11222]:
  try:detail(q)
  except:print('no',q)
 for n,t,b in arc(Path('scratch/gu/nativeNX/eng/arc/resident_eng.arc').read_bytes()):
  if b'Royal Ludroth\0' in b:print(n,b[:4],[(i,x)for i,x in enumerate(b[-int.from_bytes(b[32:36],'little'):].split(b'\0')) if x in [b'Royal Ludroth',b'Ioprey',b'Iodrome',b'Jaggi']][:10])
 for n,t,b in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc'):
  if b'Purple Ludroth\0' in b:print(n,[(i,s)for i,s in enumerate(b[-int.from_bytes(b[32:36],'big'):].split(b'\0'))if s in [b'Purple Ludroth',b'Great Wroggi',b'Royal Ludroth',b'Wroggi',b'Great Baggi']][:10])
