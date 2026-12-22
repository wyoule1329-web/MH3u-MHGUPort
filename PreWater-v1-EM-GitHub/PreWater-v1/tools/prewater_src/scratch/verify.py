from pathlib import Path
import zipfile,hashlib,json
d=Path('MH3U-Port/build')
with zipfile.ZipFile(next(Path('sources').glob('MHGU*.zip'))) as inp,zipfile.ZipFile(d/'MH3U-Port-fixed.zip') as out,zipfile.ZipFile(d/'Crown-of-Frost-fix.zip') as patch:
 names={i.filename for i in inp.infolist() if not i.is_dir()}
 assert names==set(out.namelist()) and len(names)==4708
 changes=[k for k in out.namelist() if inp.read(k)!=out.read(k)]
 assert changes==patch.namelist() and len(changes)==1 and out.read(changes[0])==patch.read(changes[0])
 print(changes)
 assert patch.testzip() is None
 assert (d/'Crown-of-Frost-fix.zip').read_bytes()==Path('scratch/patch.zip').read_bytes()
with zipfile.ZipFile('MH3U-Port/Port-tools-and-report.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for name in ['port.py','test_port.py','README.md','build/changes.csv','build/quests.csv','build/files.sha256','build/summary.json','build/Crown-of-Frost-fix.zip']:
  z.write(Path('MH3U-Port')/name, Path(name).name)
with zipfile.ZipFile('MH3U-Port/Port-tools-and-report.zip') as z:assert z.testzip() is None
