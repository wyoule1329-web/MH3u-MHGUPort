"""Rebuild the patch from three local inputs."""
from inputs import BASE
from pathlib import Path
from zipfile import ZipFile
import subprocess,sys
from arcpack import read
from hashlib import sha256
import json
def run(*args):subprocess.run([sys.executable,'-X','utf8',*args],check=True)
if __name__=='__main__':
 if Path('Patch').exists():raise SystemExit('Build in a clean directory. Patch already exists.')
 Path('base').mkdir(exist_ok=True)
 with ZipFile(BASE)as z:
  name,=[k for k in z.namelist() if k.endswith('/exefs/subsdk1')]
  Path('base/subsdk1').write_bytes(z.read(name))
 from mod import g
 Path('quest_group.dat').write_bytes(next(d for k,t,d in read(g('loc/arc/village/common.arc'))[1]if k.endswith('quest_group')))
 res=g('loc/arc/resident.arc')
 loc=Path('gu/loc/arc/resident.arc');loc.parent.mkdir(exist_ok=True,parents=True);loc.write_bytes(res)
 Path('gu/table').mkdir(exist_ok=True)
 bank={k.split(chr(92))[-1]:d for k,t,d in read(res)[1]if k.startswith('table'+chr(92))}
 for i in (1,2,4,7,8,9,10):
  key=f'weapon{i:02}BaseData';Path(f'gu/table/{key}.w{i:02}d').write_bytes(bank[key])
 for scr in ('hunt','hooks','dragon','outfit','smith','night','dusk','sand','tower','verify','motioncheck','siegecheck','regression','counts','forgecheck','armorcheck','placement','armcheck','hallcheck','v5check','sandcheck'):
  run(scr+'.py')
  if scr=='motioncheck':run('motioncheck.py','--holy')
 if Path('expected.json').exists():
  manifest=json.loads(Path('expected.json').read_text())
  assert {i.relative_to('Patch').as_posix()for i in Path('Patch').rglob('*')if i.is_file()}==set(manifest)
  different=[k for k,r in manifest.items()if sha256((Path('Patch')/k).read_bytes()).hexdigest()!=r['after']]
  print('Files with different SHA-256 from the release:',different,flush=True)
  if different:sys.exit(1)
