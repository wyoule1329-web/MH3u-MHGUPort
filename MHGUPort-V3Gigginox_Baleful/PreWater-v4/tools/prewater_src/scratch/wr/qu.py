from refs import *
for p in sorted(Path('scratch/sp5/gu/nativeNX/loc/arc/quest').glob('*.arc')):
 q=int(p.stem[1:])
 try:rows=quest(q)
 except:continue
 e=next(b for n,t,b in rows if n.startswith('eng/quest/'))
 b=next(b for n,t,b in rows if n.startswith('loc/quest/questData/'))
 if b'Misty' in e or b'Peaks' in e or b'Harvest Tour' in e or b[100]==47 or b[100]==16:print(q,b[20],e[58:].split(b'\0')[0],e.split(b'\0')[-4],rows[0][0])
for name in ['em016_00','ems011_00','em047_00','em085_02']:
 rows=mon(name)
 print(name,[(n.split('/')[-1],hex(t),len(b)) for n,t,b in rows if 'hagi_' in n or 'area_patrol' in n or 'map_info' in n or 'collision' in n][:10])
 print('top',[(n,hex(t),len(b)) for n,t,b in rows if n.startswith('enemy/') and t not in [MOD,MRL,TEX] and not 'sound' in n][:8])
