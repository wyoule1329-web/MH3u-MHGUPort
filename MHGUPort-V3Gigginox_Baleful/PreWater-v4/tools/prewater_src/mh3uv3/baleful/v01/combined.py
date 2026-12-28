from pathlib import Path
from mod import *
from catalog import tables
from collections import defaultdict
from hashlib import sha256
from zipfile import ZipFile
import json,math
f=next(Path('release').glob('*for-v20.zip'))
pkg=ZipFile(f)
meta=json.loads(Path('release/manifest.json').read_text())
assert len(pkg.namelist())==len(meta)==40
for k,vv in meta.items():
 assert sha256(pkg.read(k)).hexdigest()==vv['sha256']
 if vv['replaces']:assert sha256((Path('prior')/k).read_bytes()).hexdigest()==vv['replaces']
assert sum(bool(x['replaces']) for x in meta.values())==5
assert not any(j in meta for j in ('romfs/nativeNX/arc/enemy/em003_12.arc','romfs/nativeNX/arc/enemy/ems044_12.arc','romfs/nativeNX/'+quest(11162)))
db=defaultdict(list);sz=0
for name in vs:
 if not name.startswith('mhgu_de/')or not name.endswith('.bin'):continue
 path='romfs/nativeNX/'+name
 data=pkg.read(path) if path in meta else v(name)
 sz+=(len(data)+15)&~15
 for k,i,n,h,d in tables(data):db[k].append((i,n,h,d))
assert sz<0x1c0000
print('PASS ZIP manifest, five v20 baseline hashes, merged pack estimate',sz,'bytes of',0x1c0000)
new=tuple(tables(pkg.read('romfs/nativeNX/mhgu_de/tundra.bin')))
old=tuple(tables(Path('prior/romfs/nativeNX/mhgu_de/tundra.bin').read_bytes()))
for rows in db.values():rows.sort()
count=0
for (k,ix,n,h,d),(_,_,prev,_,_) in zip(new,old,strict=True):
 if prev==n:continue
 data=sorted(db[k])
 assert data[-1][:2]==(ix,n)
 for left,right in zip(data,data[1:]):
  assert left[0]+left[1]==right[0],(k,left[:2],right[:2])
 count+=1
print('PASS',count,'expanded tables checked against prior mod packs for gaps and overlapping IDs.')
resident={k.split('\\')[-1]:d for k,t,d in read(g('loc/arc/resident.arc'))[1]}
for j in range(2):
 stats=db[r'table\armorSeriesData'][-1][3][127*(2+j)+103:127*(2+j)+108]
 a=8+(853+j)*127+103
 assert stats==resident['armorSeriesData'][a:a+5]
 rarity,cap,limit,base,curve=stats
 assert rarity+1==8 and cap+limit==7
 steps=resident['armorBuildData'][8+20*curve:8+20*curve+6]
 assert base+sum(steps)==(91 if j else 150)
 print('PASS',('Gunner' if j else 'Blademaster'),'Gigginox Z matches Khezu X rarity and defense growth.',base,'to',base+sum(steps),'per piece.')
for j in range(5):
 k=f'table\\armorCreateA{j:02}'
 bit=up('<I',pkg.read('exefs/subsdk1'),0x1799c8+4*(1+j))[0]
 assert (db[k][-1][0]+1)*4==bit+4
for j in (6,7,11,12):
 k=f'table\\weaponCreateW{j:02}'
 bit=up('<I',pkg.read('exefs/subsdk1'),0x1799c8+4*(7+j))[0]
 assert (db[k][-1][0]+1)*4==bit+4
print('PASS Smithy history bits align with the new forge rows for all five armor slots and four weapon classes.')
