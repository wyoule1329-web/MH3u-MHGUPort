"""Create two independent merge-in-place updates for the verified NoSwim build."""
from wbase import *
import lucent_hud,check_hud,weapon_materials,validate_weapons,horn_check
import io
WEAPONS='NoSwim-1-Weapon-Textures.zip'
HUD='NoSwim-2-Lucent-Icon.zip'
PREVIEW='NoSwim-Steel-Horn.png'
def archive(files):
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for p,b in sorted(files.items()):
   assert p in cat['files'] and p.startswith(('exefs/','romfs/')) and b!=snapshot(p)
   info=zipfile.ZipInfo(p);info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
   z.writestr(info,b,compresslevel=9)
 with zipfile.ZipFile(buf)as z:
  assert z.testzip() is None
  assert set(z.namelist())==set(files)
  assert all(z.read(p)==b for p,b in files.items())
 return buf.getvalue()
def verify_disk():
 files={}
 for p in (WEAPONS,HUD):
  with zipfile.ZipFile(p)as z:
   assert z.testzip() is None and not (set(files)&set(z.namelist()))
   files.update({n:z.read(n) for n in z.namelist()})
  print(p,Path(p).stat().st_size,hashlib.sha256(Path(p).read_bytes()).hexdigest())
 assert len(files)==28 and set(files)=={p for src,p in weapons()}|{f.SUB}
 validate_weapons.verify(files)
 check_hud.verify(files[f.SUB])
 view=horn_check.check(files[horn_check.HORN])
 Image.fromarray(view).save(PREVIEW,optimize=True)
 Path(PREVIEW).chmod(0o644)
if __name__=='__main__':
 files={p:weapon_materials.rebuild(src,p) for src,p in weapons()}
 b=lucent_hud.patch()
 assert len(files)==27
 for path,raw in [(WEAPONS,archive(files)),(HUD,archive({f.SUB:b}))]:
  target=Path(path)
  if target.exists():assert target.read_bytes()==raw
  else:target.write_bytes(raw)
  target.chmod(0o644)
 verify_disk()
