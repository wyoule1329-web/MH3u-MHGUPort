"""Build incremental overlays for a verified Phase 2d backup."""
from base import *
import green2e,checkshots,priorchecks2c as reg,sand2e,contextlib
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
def build(out):
 out.mkdir(parents=True,exist_ok=False)
 with (out/'Validation.txt').open('x',encoding='utf-8') as report,contextlib.redirect_stdout(report):
  print('PreWater 2e. Offline archive checks and ARM code tests with simulated engine services. No in-game playback.')
  checkshots.stock_compare()
  b=green2e.module()
  for i in range(3):
   start,va,n=struct.unpack_from('<III',b,16+i*16)
   stamp=b[160+32*i:192+32*i]
   assert not any(stamp) or stamp==hashlib.sha256(b[start:start+n]).digest()
  checkshots.combat(b);reg.paths(b);reg.records(b);reg.frame_test(b)
  manifest={}
  for name,k,v in [('1-Green-Narga-and-Code.zip',CORE,b),('2-Sand-Barioth.zip',SAND,sand2e.build())]:
   assert v!=get(k)
   create(out/name,{k:v})
   manifest[ROOT+k]={'phase2d':digest(get(k)),'phase2e':digest(v),'package':name}
  (out/'Manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':build(Path(sys.argv[1]))
