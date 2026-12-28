"""Resolve the mesh material names in the install files against their local MRL libraries."""
from actor import *
import zlib
total=0
for f in sorted(ROOT.rglob('*.arc')):
 if '/quest/' in f.as_posix():continue
 ar=read(f.read_bytes())[1]
 material_ids={up('<I',d,up('<I',d,24)[0]+60*j+4)[0] for _,_,d in ar if d[:4]==b'MRL\0' for j in range(up('<I',d,8)[0])}
 for k,t,d in ar:
  if t!=M:continue
  mat=set(tm.parse(d)['material_names'])
  for name in mat:
   assert ~zlib.crc32(name.encode())&0xffffffff in material_ids,(k,name)
  total+=len(mat)
print('PASS',total,'model material bindings against local MRL libraries.')
