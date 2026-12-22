from show import *
import xfs
from volcanic import arr,TYPES,INFO
def see():
 rows=list(arc(v3(NX+'arc/enemy/em047_13.arc')))
 print('info base',INFO)
 for n,t,b in rows:
  if t==TYPES['map_info']:
   for j in [3,4,5,8]:
    o=12+86*(j-1)
    print(j,struct.unpack_from('<4H',b,o),[struct.unpack_from('<3H',b,o+8+6*i) for i in range(11)if f.h(b,o+8+6*i)])
  if t in [TYPES[x] for x in ['area_link','area_select','area_patrol','area_eat']]:
   a=[x for x in xfs.walk(xfs.parse(b))if 'mMapNo'in x]
   print(n,sorted({x['mMapNo']for x in a}))
   for it in a:
    if it['mMapNo']==4: print(str(it)[:300])
if __name__=='__main__':see()
