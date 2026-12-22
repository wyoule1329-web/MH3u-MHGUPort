import eq
from an import *
from concurrent.futures import ThreadPoolExecutor
s=[f'arc/player/mod/{sex}/pl{num}/{sex}_{part}{num}.arc'for num in [171,172,165,166]for sex in 'mf'for part in ['helm','body','arm','leg','wst']]
with ThreadPoolExecutor(3)as e:paths=list(e.map(eq.extract,s))
for p in paths[:2]+[eq.extract(eq.weapon(i,10))for i in [7,1,2,10]]:
 for n,t,d in cafe_arc(p):
  if t==TEX:print(n,d[13],end=' ')
  if t!=MOD:continue
  h=struct.unpack_from('>4s4H13I',d)
  print('\n',n,h[2:5],h[-6:],[(hex(t[0]),t[1],hex(t[2]),hex(t[3]),hex(t[6]),t[8],t[11])for i in range(min(3,h[3]))for t in[struct.unpack_from('>HHIIIIIIIIBBHHHI',d,h[-3]+48*i)]])
