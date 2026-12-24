from pathlib import Path
import zipfile,hashlib
b=Path('Sandy-Plains-v4/build')
full=Path('SandyPlainsV4.zip')
src=b/'Sandy-Plains-G1-v4-update.zip'
with zipfile.ZipFile(src) as z,zipfile.ZipFile('SandyPlainsV3.zip') as old:
 assert z.testzip()==None and set(z.namelist())>set(old.namelist())
 changes=[k for k in z.namelist() if k not in old.namelist() or z.read(k)!=old.read(k)]
 print('changed',len(changes),[n.split('/')[-1] for n in changes])
 assert len(set(z.namelist())-set(old.namelist()))==30 and len(changes)<46
 (b/'changed-from-v3.txt').write_text('\n'.join(changes)+'\n')
 groups=[[],[],[]];weights=[0]*3
 for e in sorted(z.infolist(),key=lambda i:-i.compress_size):
  j=weights.index(min(weights));weights[j]+=e.compress_size;groups[j].append(e.filename)
 allpaths=set()
 for i,group in enumerate([z.namelist()]+groups):
  f=Path(f'SandyPlainsV4-{i}.zip') if i else full
  with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as out:
   for n in sorted(group):
    inf=zipfile.ZipInfo(n);inf.external_attr=0o100644<<16
    out.writestr(inf,z.read(n),compress_type=zipfile.ZIP_DEFLATED,compresslevel=8)
  f.chmod(0o644)
  with zipfile.ZipFile(f) as out:
   assert out.testzip()==None
   assert len(out.namelist())==len(group) and all(out.read(n)==z.read(n) for n in group)
   if i:
    assert allpaths.isdisjoint(group)
    allpaths.update(group)
  print(f,len(group),f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
 assert allpaths==set(z.namelist())
