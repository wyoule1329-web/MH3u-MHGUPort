"""Build and test in a clean source-kit folder using separately supplied inputs."""
import os,sys,json,subprocess,zipfile,shutil,hashlib
from pathlib import Path as P
if not __debug__:sys.exit("Enable Python assertions to build.")
os.chdir(P(__file__).absolute().parent)
os.environ.update(PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1')
os.environ.pop('V3_ROOT',None)
if P('Patch').exists() or P('release').exists():sys.exit("Start in a fresh kit folder without Patch or release.")
from mod import g,gs,read
from paths4 import hx
k=P('base/khezu.arc')
if not k.exists():
 k.parent.mkdir(exist_ok=True)
 k.write_bytes(g('arc/enemy/em003_00.arc'))
assert hx(k.read_bytes())=='843008fe1231d511767b33a9f2067047b4ecb773adb48e870547801550b9b06d'
group,=[d for a,t,d in read(g('loc/arc/village/common.arc'))[1]if a==r'quest\quest_group']
P('quest_group.dat').write_bytes(group)
release=P('release');release.mkdir()
with (release/'Verification.txt').open('w',encoding='utf8')as report:
 def log(msg):
  print(msg,flush=True)
  print(msg,file=report,flush=True)
 log('Baleful Gigginox v1 | Offline verification against Gigginox v20 | MHGU 1.4')
 log('ARM tests use simulated engine calls and memory. No live hunt or save data used.')
 for script in 'runtime_bale hunt outfit boss portrait forge placement checks battlecheck objectives armorcheck validate'.split():
  print('Running',script,flush=True)
  res=subprocess.run([sys.executable,'-u',script+'.py'],stdout=subprocess.PIPE,check=True)
  if res.stdout:log(res.stdout.decode().strip())
 shutil.copyfile('Recipes.csv',release/'Recipes.csv')
 files=sorted(p for p in P('Patch').rglob('*') if p.is_file())
 paths={p.relative_to('Patch').as_posix():p for p in files}
 full=release/'Baleful-Gigginox-G2-v1-for-v20.zip'
 manifest={}
 with zipfile.ZipFile(full,'w')as z:
  for name,path in paths.items():
   data=path.read_bytes();before=P('prior')/name
   manifest[name]={'sha256':hx(data),'bytes':len(data),'replaces':hx(before.read_bytes())if before.exists()else None}
   key=zipfile.ZipInfo(name);key.create_system=3;key.external_attr=0o100644<<16
   z.writestr(key,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 with zipfile.ZipFile(full)as z:
  assert z.testzip() is None and z.namelist()==list(paths)
  assert all(z.read(k)==p.read_bytes() for k,p in paths.items())
 (release/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 log('PASS ZIP round trip for all 40 files. SHA-256 '+hx(full.read_bytes()))
