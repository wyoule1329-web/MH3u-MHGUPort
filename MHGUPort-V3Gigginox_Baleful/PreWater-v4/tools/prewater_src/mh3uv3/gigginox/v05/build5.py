"""Build the incremental v5 patch using only the supplied v4 overlay."""
from paths4 import *
import sys,subprocess,argparse,json
def run():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--v4',type=Path,required=True)
 p.add_argument('--out',type=Path,default=Path('build-v5'))
 a=p.parse_args();kit=Path(__file__).resolve().parent
 assert __debug__, 'Use normal Python without -O'
 data=json.loads((kit/'source.json').read_text())
 inputfile=a.v4.resolve(strict=True)
 a.out.mkdir(exist_ok=False,parents=True);os.chdir(a.out)
 z=zipfile.ZipFile(inputfile) if inputfile.is_file()else None
 for k,h in data.items():
  v=z.read(k)if z else (inputfile/k).read_bytes()
  assert hx(v)==h,k
  (src/k).parent.mkdir(parents=True,exist_ok=True);(src/k).write_bytes(v)
 if z:z.close()
 produce()
 target=Path('Gigginox-G2-v4-to-v5.zip')
 manifest={}
 with Path('Verification.txt').open('w')as checks:
  for module in ['arm5','test5']:
   subprocess.run([sys.executable,'-u',str(kit/(module+'.py'))],check=True,stdout=checks)
  with zipfile.ZipFile(target,'w')as z:
   for k in sorted([bpath,gpath,ns]):
    d=(base/k).read_bytes();entry=zipfile.ZipInfo(k,(2026,1,1,0,0,0));entry.external_attr=0o100644<<16
    z.writestr(entry,d,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
    manifest[k]={'v4':data[k],'v5':hx(d)}
  with zipfile.ZipFile(target)as z:
   assert z.testzip()is None
   for k,row in manifest.items():assert hx(z.read(k))==row['v5']
  print('PASS Verified three patch members by CRC and SHA-256.',file=checks)
 Path('upgrade.json').write_text(json.dumps(manifest,indent=2))
 print('Built',target.resolve())
def produce():
 import gg5,model5,effects5,scripted
 Z=read((src/gpath).read_bytes())[1]
 gg5.fit(Z);save(gpath,Z)
 R=read((src/bpath).read_bytes())[1]
 model5.color(R);model5.status(R);effects5.worldcasts(R);save(bpath,R)
 emit(ns,scripted.patched())
if __name__=='__main__':run()
