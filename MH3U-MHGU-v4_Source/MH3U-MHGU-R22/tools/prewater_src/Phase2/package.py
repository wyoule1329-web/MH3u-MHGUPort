"""One full update, three independent ZIPs and one restore ZIP."""
from verify import *
from base import ROOT, OUT
assert ROOT=="MHGU Definitive Edition-MH3u NoSwim/"
from zipfile import ZipFile, ZipInfo,ZIP_DEFLATED
import csv

def create(name,rows):
 path=OUT/(name+'.zip')
 with ZipFile(path,'x') as z:
  for p,d in sorted(rows.items()):
   info=ZipInfo(ROOT+p,(2026,1,1,0,0,0))
   info.external_attr=0o100644<<16
   z.writestr(info,d,compress_type=ZIP_DEFLATED,compresslevel=7)
 with ZipFile(path) as z:
  assert len(rows)==len(z.infolist())
  assert all(z.read(ROOT+n)==data for n,data in rows.items())
 print(path.name,len(rows),path.stat().st_size,'bytes. Readback passed.')

def main():
 new={CORE:module(),**quests(),**pictures(),**maps()}
 assert len(new)==117 and all(d!=get(n) for n,d in new.items())
 checked=check(new)
 old={n:get(n) for n in new}
 OUT.mkdir(parents=True,exist_ok=False)
 create('PreWater-Phase2',new)
 groups=[('1-Quests-and-Icons',{n:d for n,d in new.items()if n not in (mp(40),mp(42))}),
         ('2-Sandy-Plains',{mp(40):new[mp(40)]}),('3-Coastal-Volcano',{mp(42):new[mp(42)]})]
 assert sum(len(p) for _,p in groups)==len(new)
 assert {n:b for _,p in groups for n,b in p.items()}==new
 for key,part in groups:create(key,part)
 create('Restore-PreWater-V2',old)
 with (OUT/'Monster-Log.csv').open('w',encoding='utf-8',newline='')as f:
  w=csv.writer(f)
  w.writerow(['Monster','Reference quest ID','Result icon ID','Offline check'])
  for name,q,idx in sorted(checked):
   w.writerow([name.replace('_',' ').title(),q,idx,'Passed'])
 meta={ROOT+n:{k:hashlib.sha256(db[n]).hexdigest() for k,db in [('v2',old),('phase2',new)]}for n in sorted(new)}
 (OUT/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
