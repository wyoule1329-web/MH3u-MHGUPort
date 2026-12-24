from fields import *
from port import arc
from collections import Counter
z=[zipfile.ZipFile(f) for f in ['CoastalVolcanoV7.zip','SandyPlainsV8.zip','Lucent-v5/build/MH3U-Port-Lucent-v5.zip']]
def get(n):
 return next(v.read(ROOT+n) for v in z if ROOT+n in v.namelist())
def read(n):return get(NX+n)
def quest(q):
 p=f'loc/arc/quest/q{q:07}.arc'
 try:b=read(p)
 except StopIteration:b=(Path('scratch/sp5/gu/nativeNX')/p).read_bytes()
 return list(arc(b))
