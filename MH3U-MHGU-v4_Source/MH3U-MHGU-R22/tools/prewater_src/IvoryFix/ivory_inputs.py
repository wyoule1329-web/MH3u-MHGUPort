from release_preview import *
from validate_weapons import Installed
from functools import lru_cache
BASE=NX+'mhgu_de/ivory_lagiacrus.bin'
@lru_cache(None)
def prev():return unpack()
def base_file(n):return prev()[n] if n in prev() else live(n)
class Current(Installed):
 def namelist(self):return list(dict.fromkeys(super().namelist()+[ROOT+n for n in prev()]))
 def read(self,k):return base_file(k[len(ROOT):])
@lru_cache(None)
def current():return f.Data(Current(),gu,CAFE)
def ivorylines():
 for tag,b in f.sections(base_file(BASE)):
  if tag!=b'TBLA':continue
  for name,r,rows in f.rows(b):
   if not name.endswith('BaseData')or 'weapon' not in name:continue
   k=int(name[-10:-8])
   yield k,r[8],rows
if __name__=='__main__':
 print([(k,len(b))for k,b in f.sections(base_file(BASE))])
 for k,i,rows in ivorylines():
  models=sorted({f.h(b,4)for b in rows})
  print(k,i,[strings()[k,f.u(b)] for b in rows],models,'snd',[f.h(b,6)for b in rows])
  for m in models:
   p=path(k,m)
   others=[(j,strings()[k,j]) for j,b in enumerate(current().existing(f'weapon{k:02}BaseData'))if f.h(b,4)==m and not i<=j<i+len(rows)]
   print('  profile',list(struct.unpack('<III4B',pw(k,m))),'in mod',p in cat['files'],'other',others)
   if p in cat['files']:
    r=arows(p)
    print('  ',[(n.split('/')[-1],hex(t)[-3:]) for n,t,b in r])
    for n,b in select(r,MOD).items():print('  ',n,mod.parse(b)['bones'],names(b))
BANK={0:'Lsword',1:'Sword',2:'Hammer',3:'Lance',4:'Hbg',6:'Lbg',7:'Lsword2',8:'Axe',9:'Gunlance',10:'Bow',11:'WSword'}
@lru_cache(None)
def refs():
 elf=ELF.read_bytes()
 records={}
 for k,i,rows in ivorylines():
  text=current().text[0][BANK[k]]
  pos=equip.ptable(elf,0xf02d5c+4*k)
  step=100 if k in (4,6,10)else 28
  ids=[]
  for j,b in enumerate(rows):
   assert f.u(b)==i+j
   key=strings()[k,i+j]
   num,=[a for a,w in enumerate(text)if w==key]
   ids.append(struct.unpack_from('>H',elf,pos+step*num)[0])
  assert len(set(ids))==1,(k,ids)
  assert len({f.h(b,4)for b in rows})==1
  records[k]=(ids[0],f.h(rows[0],4),i,len(rows))
 return records
@lru_cache(None)
def original(k):
 name=armor.eq.weapon(k,refs()[k][0])
 if (CAFE/name).exists():return crows(name)
 eq=armor.eq
 from tempfile import TemporaryDirectory
 with TemporaryDirectory(dir='/dev/shm')as tmp:
  p=Path(tmp)/'donor.arc'
  p.write_bytes(eq.subprocess.check_output(['scratch/wua',eq.wua,eq.lst[name]]))
  return list(cafe_arc(p))
