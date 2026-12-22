from ref import *
from tower import TEX,MOD,MRL
import mod
gu=Path('scratch/gu/nativeNX')
def mon(m):
 if type(m)==int:return list(cafe_arc(CAFE/f'arc/enemy/em{m:03}.arc'))
 fn='arc/enemy/'+m+'.arc'
 return list(arc((gu/fn).read_bytes() if (gu/fn).exists() else read(fn)))
