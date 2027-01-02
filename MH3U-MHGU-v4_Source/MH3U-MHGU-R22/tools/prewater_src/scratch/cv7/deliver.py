from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import shutil
b=Path('Coastal-Volcano-v7/build');s=b.parent/'src'
with ZipFile(b/'CoastalVolcanoV7-Tools.zip','w',compression=ZIP_DEFLATED,compresslevel=9) as kit:
 kit.write(s/'BUILD.md','README.md')
 for p in sorted(s.iterdir()):
  if p.is_file() and p.name not in ('BUILD.md','changes.py','lavacheck.py'):kit.write(p,'src/'+p.name)
 for name in ['coordinates.csv','views.csv','field.log','migration.log','water.log','rocks.log','uroktor.log','publish.log','SHA256SUMS.txt','test.log','regression.log','edges.log','preview.log','build.log']:
  kit.write(b/name,'checks/'+name)
 kit.write(b/'RestoreCoastalV6.zip','RestoreCoastalV6.zip')
for p in sorted(b.glob('CoastalVolcanoV7*')):
 target=Path('/workspace')/p.name
 if p.suffix=='.zip':
  with ZipFile(p) as zip:assert zip.testzip() is None
 assert not target.exists()
 before=sha256(p.read_bytes()).digest()
 shutil.move(p,target);target.chmod(0o644)
 assert before==sha256(target.read_bytes()).digest()
 print(target,target.stat().st_size)
