from functools import lru_cache
from three import *
from data import *
import numpy as np
@lru_cache(None)
def h3(i):return next(d for n,t,d in arc3(pull(f'arc/enemy/em{i:03d}.arc')) if d[:4]==b'\x00DTH')[16:]
@lru_cache(None)
def hg(i):
 return next(b for n,t,b in port.arc(Path(f'scratch/gu/nativeNX/arc/enemy/em037_0{i}.arc').read_bytes()) if n.endswith(f'0{i}_attackdata'))[16:]
def rec(b,i):return b[i*32:(i+1)*32]
if __name__=='__main__':
 for j in [59,60,61]:
  b=h3(j)
  print(j,len(b)//32,[(i,hex(struct.unpack_from('>I',b,32*i+16)[0])) for i in range(len(b)//32) if any(rec(b,i)[16:20])])
 for j in [59,61]:
  print(j,[(i,rec(h3(j),i)[:2].hex(),rec(h3(j),i)[4],rec(h3(j),i)[5]) for i in range(len(h3(j))//32)])
 print('gu',[(i,rec(hg(0),i)[:2].hex(),rec(hg(0),i)[4],rec(hg(0),i)[5]) for i in range(32)])
