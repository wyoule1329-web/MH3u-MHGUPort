from table3 import *
import forge, test3, tower
gu=Path('scratch/gu/nativeNX')
cafe=Path('scratch/3u')
old=lambda k:z.read(ROOT+k)
files={forge.SUB:forge.module(old(forge.SUB)),forge.TUNDRA:forge.forge(z,gu,cafe),tower.COMMON:tower.common(cafe,old)}
files.update({tower.STAGE+f'a0{i}.arc':Path('scratch/v3%d.arc'%i).read_bytes() for i in [0,1]})
read=lambda k:files[k] if k in files else old(k)
import traceback
for f,args in [(test3.gear,[read,gu]),(test3.camp,[read]),(test3.geom.check,[read])]:
 try:f(*args)
 except Exception:traceback.print_exc()
