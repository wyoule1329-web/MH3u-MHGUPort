from find import *
import json
from collections import Counter
from port import arc
if __name__=='__main__':
 rows=[]
 for n in Z.namelist():
  if '/loc/arc/quest/q' not in n or not n.endswith('.arc'):continue
  es=list(arc(Z.read(n)))
  d=next((b for k,t,b in es if k.startswith('loc/quest/questData/')),b'')
  if len(d)!=369:continue
  q=struct.unpack_from('<I',d,12)[0];id=struct.unpack_from('<H',d,32)[0];act=struct.unpack_from('<H',d,100)[0]
  text=next((b for k,t,b in es if k.startswith('eng/quest/questData/')),b'')
  rows.append((q,id,act,d[18],d[20],text[58:].split(b'\0')[0].decode(errors='replace'),d[214],d[105:113].hex()))
 print(len(rows))
 for row in sorted(rows):
  if row[3]>=11 and (row[1]&255 in (1,2,27,30,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,80,86,87) or row[4]==8):print(*row)
 print([n[len(ROOT+NX):] for n in Z.namelist() if '/arc/' in n and '/eng/' in n and '/stage/' not in n][:40])
 maps=list(arc(read('loc/arc/stage/map_com/m32.arc')))
 print('M32',len(maps),[n.split('/')[-1] for n,t,b in maps if '/map_info/' in n])
 print('M32',[(n,hex(t))for n,t,b in maps if 'enemy/' in n][:8])
