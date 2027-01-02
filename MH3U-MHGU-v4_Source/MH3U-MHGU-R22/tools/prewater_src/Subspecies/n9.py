from runtime8 import *
import armor,d7
from find import msg
import roster
packs3=['SteelGreen-V2-Update.zip']+[f'SteelGreen-V3-{x}.zip' for x in ('1-Core','2-Steel','3-Green')]
zs=[zipfile.ZipFile(p) for p in (packs+packs3)]
def base(n):
 for z in reversed(zs):
  if ROOT+n in z.NameToInfo:return z.read(ROOT+n)
 return live(n)
mod3=base(f.SUB)
d7.raw=mod3
class Old(Latest):
 def read(self,p):return base(p[len(ROOT):])
 def namelist(self):return list(dict.fromkeys(super().namelist()+[n for z in zs for n in z.namelist()]+Z.namelist()+patch.namelist()+prior.namelist()))
def data():return f.Data(Old(),gu,CAFE)
def known():return {n[len(ROOT):] for n in Old().namelist()}|set(json.load(open('sources/3.index.json')))
def gurows(q):return list(arc(base(NX+f'loc/arc/quest/q{q:07}.arc')))
if __name__=='__main__':
 d=data();a=d.text[0]
 print('pool',d.pool)
 print('free',sorted(set(range(11101,11500))-{int(x.split('/q')[-1][:-4])for x in known()if re.search(r'/q0011[0-9]{3}\.arc$',x)}-{q for q,n in s.Sim(mod3).table()}))
 for k in ['Helm','Body','Arm','Waist','Leg']:
  print(k,[(i,n)for i,n in enumerate(a[k]) if 'Duram' in n or 'Barioth' in n])
 print('stock',[(j,k)for j,k in enumerate(msg(next(b for n,t,b in arc((gu/'eng/arc/resident_eng.arc').read_bytes())if n.endswith('/monsterName_eng'))))if 'Duram' in k or 'Barioth'in k or 'Baggi' in k])
 print('item',[(j,k)for j,k in enumerate(msg(d.stock['itemData_eng'])[::2])if 'Duram' in k or 'Barioth'in k or 'Amber Tusk' in k])
 print('series',[(j,k)for j,k in enumerate(msg(d.stock['armorSeriesData_eng'])[::10])if 'Duram' in k or 'Barioth'in k])
 for p in sorted(Path('scratch/sp5/gu/nativeNX/loc/arc/quest').glob('q0011*.arc')):
  rows=list(arc(p.read_bytes()));b=rows[-1][2];name=next((d[58:].split(b'\0')[4].decode() for n,t,d in rows if n.startswith('eng/')),'')
  if 'Barioth' in name or 'Duram' in name:print(p.stem,rows[0][0],name,b[214])
