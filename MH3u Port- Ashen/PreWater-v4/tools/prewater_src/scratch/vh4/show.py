from equip import *
Z=zipfile.ZipFile('VenomHuntsV3.zip')
def v3(n):
 return Z.read(ROOT+n) if ROOT+n in Z.namelist() else get(n)
def armor(q,s,p):
 path=NX+f'arc/player/com/{s}/{q}/{p}.arc'
 rows=arc((gu/path[len(NX):]).read_bytes()) if q in (533,534) else arc(v3(path))
 return mod.parse(next(b for n,t,b in rows if t==MOD))
def show(m):
 print('remap',list(m['remap'][:24]),'box',np.round(m['aabb'][:3],1),m['invbind'][0][0])
 for j,k in enumerate(m['bone_list']):
  print('%2d %3d p%3d mi%3d'%(j,k['index'],k['parent'],k['mirror']),np.round(m['local'][j][12:15],1), np.round(np.array(m['aabb'][:3])-m['invbind'][j][12:15],1))
if __name__=='__main__':
 for q in [533,541,543]:
  for p in ('wst','leg'):
   print(q,p);show(armor(q,'m',p))
