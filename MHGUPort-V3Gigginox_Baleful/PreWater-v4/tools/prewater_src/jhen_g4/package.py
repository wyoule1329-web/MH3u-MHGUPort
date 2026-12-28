from inputs import BASE
from apply_to_copy import *
from mod import az
root=next(k[:-len('exefs/subsdk1')]for k in az.namelist() if k.endswith('exefs/subsdk1'))
dest='MH3uV2 - PreWater v4 Jhen Mohran G4 v6/'
manifest={}
for p in sorted(Path('Patch').rglob('*')):
 if not p.is_file():continue
 k=p.relative_to('Patch').as_posix();before=sha(az.read(root+k)) if root+k in az.namelist() else None
 manifest[k]={'before':before,'after':sha(p.read_bytes())}
assert len(manifest)==84 and sum(r['before'] is not None for r in manifest.values())==9
assert not any(r['before'] and 'quest' in k for k,r in manifest.items())
Path('manifest.json').write_text(json.dumps(manifest,indent=2))
dependencies={k[len(root):]:sha(az.read(k)) for k in az.namelist() if k.startswith(root+'romfs/nativeNX/mhgu_de/') and k.endswith('.bin')}
Path('base-checks.json').write_text(json.dumps(dependencies,indent=2))
print(len(manifest),'files in patch, 75 new, 9 edited.')
full=Path('PreWater-v4-Jhen-G4-v6-Suyu.zip')
apply(BASE,full)
with zipfile.ZipFile(full) as z:
 prior=[k[len(root):]for k in az.namelist()if not k.endswith('/')]
 assert set(z.namelist())=={dest+k for k in set(manifest)|set(prior)}
 checked=0
 for k in prior:
  if k in manifest:continue
  assert sha(z.read(dest+k))==sha(az.read(root+k)),k
  checked+=1
 print('SHA-256 comparison with supplied v4 ZIP verified',checked,'byte-identical original files and',len(z.namelist()),'total files. No paths removed.')
 print('Original quest headers identical:',sum('/questData_' in k and k.endswith('.ext') for k in prior))
