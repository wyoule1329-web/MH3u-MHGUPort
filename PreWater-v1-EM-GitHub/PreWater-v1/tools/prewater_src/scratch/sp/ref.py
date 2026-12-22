from look import *
import numpy as np
def head():
 for p in sorted(Path('scratch/3u/quest/us').glob('q_*.quest')):
  a=p.read_bytes()
  n=int.from_bytes(a[8:12],'little')
  if b'Sandy Plains' in a[:200] or b'Harvest Tour' in a[:100]:print(p.stem,a[12:12+min(60,n)].decode(errors='replace'),len(a))
 for n,t,d in st(2):
  if 'a01' in n or not 'a0' in n and not 'a1' in n:print(n,hex(t),d[:4],len(d))
 for n,t,d in st(2,1):
  if t==0x58a15856 or t==0x2749c8a8:print(n,d[:4],len(d),hex(t))
 for p in files:
  if p.startswith('pop/m002_'):
   d=pull(p)
   print(p,len(d),d[:32].hex())
if __name__=='__main__':head()
