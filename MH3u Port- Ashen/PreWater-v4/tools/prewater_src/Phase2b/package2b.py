"""Prepare and validate the incremental patch for the installed Phase 2 build."""
from base import *
from module2b import module
from green import green
from camp import tower
from check2b import check
import csv,contextlib
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
assert ROOT=="MHGU Definitive Edition-MH3u NoSwim/"
def digest(b):return hashlib.sha256(b).hexdigest()
def create(path,payload):
 with ZipFile(path,'x') as zf:
  for n,b in sorted(payload.items()):
   ent=ZipInfo(ROOT+n,(2026,1,1,0,0,0))
   ent.external_attr=0o100644<<16
   zf.writestr(ent,b,compress_type=ZIP_DEFLATED,compresslevel=7)
 with ZipFile(path) as zf:
  assert zf.testzip() is None
  assert len(zf.namelist())==len(payload)
  assert {n[len(ROOT):]:zf.read(n) for n in zf.namelist() if n.startswith(ROOT)}==payload
 print(path.name,path.stat().st_size,'bytes. CRC and readback passed.')
def build(out,extra=False):
 out.mkdir(parents=True,exist_ok=False)
 with (out/'Validation.txt').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log):
  print('Phase 2b. Offline checks only. ARM module in Unicorn with mocked game services. No live MHGU playback.')
  b=module()
  for j in range(3):
   start,va,n=struct.unpack_from('<III',b,16+j*16)
   header=b[160+32*j:192+32*j]
   assert not any(header) or header==hashlib.sha256(b[start:start+n]).digest()
  checked=check(b)
  clean={CORE:b,GREEN:green(),mp(39):tower()}
  assert all(get(n)!=v for n,v in clean.items())
  create(out/'1-Monster-Log-and-Green-Narga.zip',{CORE:b,GREEN:clean[GREEN]})
  create(out/'2-Tower-3.zip',{mp(39):clean[mp(39)]})
  if extra:
   create(out/'PreWater-Phase2b.zip',clean)
   create(out/'Restore-Phase2.zip',{n:get(n) for n in clean})
  (out/'Manifest.json').write_text(json.dumps({ROOT+n:{'phase2':digest(get(n)),'phase2b':digest(v)}for n,v in clean.items()},indent=2)+'\n',encoding='utf-8')
  with (out/'Monster-Log.csv').open('x',encoding='utf-8',newline='')as f:
   w=csv.writer(f)
   w.writerow(['Monster','Reference quest','Icon ID','Offline results frame and sprite'])
   for name,q,idx in sorted(checked):
    w.writerow([name.replace('_',' ').title(),q,idx,'Passed'])
 print((out/'Validation.txt').read_text())
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('output',type=Path,help='Unused output directory')
 ap.add_argument('--extra',action='store_true',help='Also build a single combined ZIP and restore ZIP')
 args=ap.parse_args()
 build(args.output,args.extra)
