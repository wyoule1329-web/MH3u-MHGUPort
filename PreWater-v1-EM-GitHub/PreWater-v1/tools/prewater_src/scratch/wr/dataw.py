from ref import *
from tower import TEX,MOD,MRL
import mod
gu=Path('scratch/gu/nativeNX')
def mon(m):
 if type(m)==int:return list(cafe_arc(CAFE/f'arc/enemy/em{m:03}.arc'))
 fn='arc/enemy/'+m+'.arc'
 return list(arc((gu/fn).read_bytes() if (gu/fn).exists() else read(fn)))
if __name__=='__main__':
 for m in [45,48,56,16,14,'em085_02','em016_00','ems011_00','em047_00']:
  rows=mon(m)
  print(m,[(n.split('/')[-1],len(b)) for n,t,b in rows if t in (TEX,MOD) and ('enemy/' in n or n.startswith('em'))][:14])
  print([(n.split('/')[-1],hex(t),len(b))for n,t,b in rows if ('hagi' in n or 'attack' in n or 'atk' in n or 'map_info' in n)][:8])
  for n,t,b in rows:
   if t==MOD and len(b)>100000 and 'enemy' in n:
    print('model',n,b[:64].hex())
    if type(m)==str:
     o=mod.parse(b);print(o.keys() if m=='em016_00' else '',len(o['mesh_list']),Counter((r['stride'],hex(r['format']))for r in o['mesh_list']) if 'format' in o['mesh_list'][0]else list(o['mesh_list'][0].keys())[:15])
    break
