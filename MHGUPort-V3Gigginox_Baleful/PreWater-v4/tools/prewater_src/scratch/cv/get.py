from pathlib import Path
import subprocess
for s in Path('scratch/wualist').read_text().splitlines():
 if '/content/nativeCafe/' not in s:continue
 name,z=s.split('\t')
 path=name.split('nativeCafe/')[1]
 if path.startswith(('arc/ID/map/ID_map_','arc/stage/m05/','pop/m005_','quest/btl/q_11701.','quest/btl/q_11402.','quest/btl/q_11201.')):
  f=Path('scratch/3u')/path
  if not f.exists():
   d=subprocess.check_output(['scratch/wua',str(next(Path('scratch').glob('*.wua'))),name]);assert len(d)==int(z);f.write_bytes(d)
  print(f,z)
