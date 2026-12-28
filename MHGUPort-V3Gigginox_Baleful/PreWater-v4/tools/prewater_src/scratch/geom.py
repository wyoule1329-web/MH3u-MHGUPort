from study import *
import mod
def stage(i):
 return list(arc3(pull(f'arc/stage/m25/m25a0{i}.arc')))
def resource(a,t):return next(d for n,k,d in a if k==t)
def tower(i):return list(port.arc(get(f'arc/stage/m34d/a0{i}.arc')))
def gu():return list(port.arc(Path('scratch/gu/nativeNX/arc/enemy/em037_00.arc').read_bytes()))
def mh(i):return list(arc3(pull(f'arc/enemy/em{i:03}.arc')))
MOD=0x58a15856
MRL=0x2749c8a8
EMC=0x3aabba02
if __name__=='__main__':
 for i in [1,0]:
  b=resource(stage(i),MOD)
  h=struct.unpack_from('>4s4H13I',b);print(h,struct.unpack_from('>12f',b,64))
  for k in range(2):
   s=h[-3]+48*k
   print(b[s:s+48].hex())
  g=mod.parse(resource(tower(i),MOD));print(g['meshes'],g['aabb'],g['material_names'],g['mesh_list'][0]['fmt'])
 for j in (59,61):
  b=resource(mh(j),EMC);print(j,struct.unpack_from('>4s7I',b))
