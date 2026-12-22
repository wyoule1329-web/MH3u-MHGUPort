from equip import *
from collections import Counter
v2=zipfile.ZipFile('VenomHuntsV2.zip')
def src(i,s,p):
 n={543:165,544:166,541:171,542:172}[i]
 return list(cafe_arc(CAFE/f'arc/player/mod/{s}/pl{n}/{s}_{p}{n}.arc'))
def v2get(i,s,p):
 return list(arc(v2.read(ROOT+NX+f'arc/player/com/{s}/{i}/{p}.arc')))
def report(i,s,p):
 cf=src(i,s,p);gurows=v2get(i,s,p)
 print(i,s,p)
 for source,ar in [(True,cf),(False,gurows)]:
  m=mod.parse(next(le(d)if source else d for n,t,d in ar if t==MOD))
  texs=[(n.split('/')[-1],(cafe_tex(d)if source else np.array(tex.decode(d))).shape[0:2])for n,t,d in ar if t==TEX]
  print('Cafe'if source else'GU',texs)
  if source:print([(n.split('/')[-1],hex(t),len(d))for n,t,d in ar if t not in [MRL,MOD,TEX]])
  mrl=next(d for n,t,d in ar if t==MRL)
  print('bones',[(k['index'],k['parent']) for k in m['bone_list'] if k['index']>=20])
  print('materials',m['material_names'])
  print('groups',[(x['group'],x['material'],x['numVertices'])for x in m['mesh_list']if x['stride']>20])
  if not source:
   for j in range(f.u(mrl,8)):
    o=f.u(mrl,24)+60*j
    key=next(n for n in m['material_names'] if zlib.crc32(n.encode())^0xffffffff==f.u(mrl,o+4))
    print(key[-14:],hex(f.u(mrl,o+28)),f.u(mrl,o+24)>>21&255)
if __name__=='__main__':
 for s in 'mf':
  for p in ['helm','body']:report(543,s,p)
