from state import *
import re
from collections import Counter
print('Donors',[(n,len(read('arc/enemy/'+n+'.arc')))for n in ('em045_14','em037_14','em037_02')])
for q in ['em045_14','em037_00','em037_14']:
 rows=mon(q)
 print(q,[(n.split('/')[-1],len(b))for n,t,b in rows if n.startswith(('enemy/','table/')) and t not in (0x167dbbff,) ][:50])
for p in sorted(Path('scratch/sp5/gu/nativeNX/loc/arc/quest').glob('*.arc')):
 q=int(p.stem[1:]);rows=list(arc(p.read_bytes()));b=rows[-1][2]
 if f.h(b,100) in [37,45] or (b[18]==12 and b[20]==3):print(q,rows[0][0],b[18:22].hex(),b[100:109].hex(),b[214])
print('free',[(q,any(f'/q{q:07}.arc' in n for n in Latest().namelist()+list(json.load(open('sources/3.index.json'))))) for q in [11261,11262,11293,11294]])
for m in (55,60):
 print(m,[(n,len(b))for n,t,b in mon(m) if n.startswith(('enemy/','table/')) and len(b)<50000][:24])
