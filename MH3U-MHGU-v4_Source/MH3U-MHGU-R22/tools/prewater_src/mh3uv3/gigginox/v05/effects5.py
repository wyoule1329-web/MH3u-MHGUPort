"""Use the engine's code-posted world effects. The egg's parent is the terrain point."""
from paths4 import *
from pellet import records
def worldcasts(R):
 d=bytearray(R[375][2])
 assert d[:4]==b'EFL\x00'
 n,groups=up('<HH',d,16)
 assert (n,groups)==(7,4)
 for i in range(1,6):
  a,c,l,m=up('<4I',d,48+i*16)
  assert (a&255,c&255,l&255)==(min(3,i),5,17)
  e,c,l,m=[48+(p>>8)for p in (a,c,l,m)]
  assert d[c+80:c+144].split(bytes(1))[0].decode()==R[373][0]
  group=up('<I',d,c+256)[0]>>12&1023
  assert group==[0,1,2,3,2][i-1]
  life=[88,47,67,67,67][i-1]
  wr('<4I',d,l,3,life-9,6,0)
  # One shot. Keep the clutch broad. Hatchlings follow three distinct paths.
  wr('<f',d,e+64,1.)
  wr('<6f',d,c+144,*(([1.06,0.,.81,0.,1.06,0.] if i<3 else [1.26,0.,1.26,0.,1.26,0.])))
  if i>=3:
   wr('<3f',d,m+40,11.8,0.,-.048)
 change(R,375,d)
 pel=bytearray(R[399][2]);ix=list(records(pel))
 assert ix[-1][4]+160==len(pel)
 tpl=bytearray(next(r for j,k,q,b,p,r in ix if j==2 and q==31))
 assert tpl[54]==3 and tpl[58]==0 and tpl[62]==6
 tpl[134]=0
 start=next(p-len(k)-7 for j,k,q,b,p,r in ix if j==2)
 path=R[375][0].encode()
 count,=up('<I',pel,start)
 assert count==sum(j[0]==2 for j in ix)
 wr('<I',pel,start,count+3)
 for q,mask,scale in [(1520,2,.83),(1521,4,.82),(1522,8,1.)]:
  wr('<4f',tpl,32,scale,scale,scale,0.)
  wr('<HH',tpl,48,q,0xffff)
  wr('<II',tpl,72,mask,0xffffffff)
  pel+=bytes([len(path)])+path+bytes([1,0])+tpl
 change(R,399,pel)
 print('New world records',[(q,up('<I',r,72)[0]) for j,k,q,b,p,r in list(records(pel))[-3:]])
