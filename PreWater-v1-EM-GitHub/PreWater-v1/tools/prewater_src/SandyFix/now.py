from package9 import *
import test7
from functools import lru_cache
zs9=[zipfile.ZipFile(p) for p in packs9]
def latest(n):
 for z in zs9:
  if ROOT+n in z.NameToInfo:return z.read(ROOT+n)
 return base(n)
class Final(Old):
 def read(self,p): return latest(p[len(ROOT):])
 def namelist(self):return list(dict.fromkeys(super().namelist()+[n for z in zs9 for n in z.namelist()]))
@lru_cache(None)
def db():return f.Data(Final(),gu,CAFE)
def rows9(q):return list(arc(latest(NX+f'loc/arc/quest/q{q:07}.arc')))
v9=latest(f.SUB);d7.raw=v9
def qq(q):
 try:return rows9(q)
 except (KeyError,StopIteration):return quest(q)
def en(q):
 r=qq(q)
 return next(b[58:].split(b'\0')[:7]for n,t,b in r if n.startswith('eng/'))
if __name__=='__main__':
 d=db()
 for n in ['scratch/sp/common.arc','scratch/cv5/common.arc']:
  print(n,[(k,len(b))for k,t,b in arc(Path(n).read_bytes()) if 'quest_group'in k])
 print('DE',len(s.Sim(v9).table()))
 print('Baggi')
 print([(i,n)for i,n in enumerate(msg(d.stock['armorSeriesData_eng'])[::10])if 'Baggi'in n])
 for p in set(Final().namelist()):
  if not p.endswith('.bin')or not '/mhgu_de/'in p:continue
  a=latest(p[len(ROOT):])
  if a[:4]!=b'MH4P':continue
  for tag,t in f.sections(a):
   if tag==b'TXTA':
    for k,start,langs in f.labels(t):
     if k=='armorSeriesData':
      for i,name in enumerate(langs[0][::10]):
       if 'Baggi'in name:
        idx=start//10+i
        b=d.existing(k)[idx]
        print(Path(p).name,idx,name,list(b[:17]),b[106])
 print('tour')
 for q in (11197,11198,11199,11276,11156):
  r=rows9(q);b=r[-1][2]
  print(q,[x.decode()for x in en(q)[::3]],r[2][0],b[16:22].hex(),b[31])
 print('quests internal',sum(1 for n in set(Final().namelist())if re.search(r'/q\d{7}\.arc$',n)))
 print('slots',[(hex(k),hex(j-k))for k,j in [(m.start()-256,m.end()-256)for m in re.finditer(b'\0{256,}',v9[:1589248])]if k>0x150000][-22:])
