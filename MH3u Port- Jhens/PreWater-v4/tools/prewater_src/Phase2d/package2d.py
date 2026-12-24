"""Build incremental overlays for a verified Phase 2c backup."""
from base import *
import hunts,checkshots,priorchecks2c as reg,plains4,checkmap,barioth,contextlib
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
  print('PreWater 2d. Offline validation with mocked game services. No in-game playback.')
  m={**hunts.build(),SAND:barioth.sand(),**plains4.build()}
  assert len(m)==16 and all(get(n)!=v for n,v in m.items())
  checkmap.terrain(m)
  b=m[CORE]
  for i in range(3):
   start,va,n=struct.unpack_from('<III',b,16+i*16)
   stamp=b[160+32*i:192+32*i]
   assert not any(stamp) or stamp==hashlib.sha256(b[start:start+n]).digest()
  checkmap.test_startup(b)
  checkshots.combat(b);reg.paths(b);reg.records(b);reg.frame_test(b)
  manifest={}
  for name,keys in [('1-Green-Narga-and-Code.zip',[CORE,GREEN,qarc(11294)]),('2-Rust-Duramboros.zip',[RUST,qarc(11251)]),
                    ('3-Sand-Barioth.zip',[SAND]),('4-Sandy-Plains-Objects.zip',[M40,SHARED,area(4)]),
                    ('5-Sandy-Plains-Sun.zip',[area(a)for a in plains4.EXTERIOR if a!=4])]:
   create(out/name,{k:m[k] for k in keys})
   for k in keys:
    assert ROOT+k not in manifest
    manifest[ROOT+k]={'phase2c':digest(get(k)),'phase2d':digest(m[k]),'package':name}
  assert len(manifest)==len(m)
  (out/'Manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':build(Path(sys.argv[1]))
