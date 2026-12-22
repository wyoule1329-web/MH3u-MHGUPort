import numpy as np
a=np.fromfile('scratch/3u.elf','>f4')
with np.errstate(all='ignore'):
 k=np.where((a[:-2]>5600)&(a[:-2]<14900)&(a[1:-1]>-150)&(a[1:-1]<400)&(a[2:]>9900)&(a[2:]<13100))[0]
 print(len(k))
 for i in k[:30]:print(hex(i*4),a[i:i+3],a[i+3:i+4].tobytes().hex())
