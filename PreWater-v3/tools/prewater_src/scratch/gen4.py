from check4 import *
import repair
dest=['v40.arc','v41.arc','com4.arc','mon4.arc']
b=repair.update(lambda n:z.read(ROOT+n),Path('scratch/gu/nativeNX'),Path('scratch/3u'))
for (k,v),p in zip(b.items(),dest):
 print(k,len(v))
 Path('scratch/'+p).write_bytes(v)
