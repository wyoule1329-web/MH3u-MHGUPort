from find import *
import json
from collections import Counter
from port import arc
if __name__=='__main__':
 rows=[]
 for n in sorted(Path('scratch/sp5/gu/nativeNX/loc/arc/quest').glob('q*')):
  if False:continue
  es=list(arc(n.read_bytes()))
  d=next((b for k,t,b in es if k.startswith('loc/quest/questData/')),b'')
  if len(d)!=369:continue
  q=struct.unpack_from('<I',d,12)[0];id=struct.unpack_from('<H',d,32)[0];act=struct.unpack_from('<H',d,100)[0]
  text=next((b for k,t,b in es if k.startswith('eng/quest/questData/')),b'')
  rows.append((q,id,act,d[18],d[20],text[58:].split(b'\0')[0].decode(errors='replace'),d[214],d[105:113].hex()))
 print(len(rows))
 for row in sorted(rows):
  if row[1]&255 in (1,2,43,45,54,55,52,63,57,58,59,60,62,64) or row[4]==8 or row[1]>255:print(*row)
 print([n[len(ROOT+NX):] for n in Z.namelist() if '/arc/' in n and '/eng/' in n and '/stage/' not in n][:40])
 maps=list(arc(read('loc/arc/stage/map_com/m32.arc')))
 print('M32',len(maps),[n.split('/')[-1] for n,t,b in maps if '/map_info/' in n])
 print('M32',[(n,hex(t))for n,t,b in maps if 'enemy/' in n][:8])
