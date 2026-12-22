import sys,struct,zipfile,json
sys.path.insert(0,'Lucent-v4/src')
from port import arc,ROOT,NX
import mod,tex,tower,numpy as np
from pathlib import Path
from build import cafe_arc,cafe_tex
z=zipfile.ZipFile('Lucent-v3/build/MH3U-Port-Lucent-v3.zip')
def read(n):return z.read(ROOT+NX+n)
def model(n):return mod.parse(next(b for name,t,b in arc(read(n)) if t==tower.MOD))
em='arc/enemy/em037_02.arc'
if __name__=='__main__':
 for n,t,b in arc(read(em)):
  if t in (tower.TEX,tower.MOD,tower.MRL) and 'em037' in n:print(n,hex(t),len(b))
 for n,t,b in arc(read(em)):
  if 'em037' in n and t==tower.MOD:
   m=mod.parse(b)
   print(n,m['material_names'])
   for i,x in enumerate(m['mesh_list']):
    print(i,x['group'],x['material'],x['lod'],x['numVertices'],x['stride'],hex(x['fmt']))
