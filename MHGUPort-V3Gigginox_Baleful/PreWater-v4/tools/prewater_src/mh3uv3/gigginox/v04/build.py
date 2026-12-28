"""Build an incremental upgrade from the released v3 overlay and local game inputs."""
from paths4 import *
import argparse,sys,subprocess,json,shutil
def main():
 if not __debug__:raise RuntimeError('Enable Python assertions')
 kit=Path(__file__).resolve().parent
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--v3',type=Path,required=True,help='Gigginox-G2-v3-for-Jhen-v6.zip or installed v3 directory')
 p.add_argument('--wua',type=Path,required=True)
 p.add_argument('--zamite',type=Path,required=True,help='ems044_00.arc or original ROMFS zip')
 p.add_argument('--out',type=Path,default=Path('gigginox-v4-build'))
 args=p.parse_args()
 v3=args.v3.resolve(strict=True); host=args.zamite.resolve(strict=True)
 os.environ['GIGGI_WUA']=str(args.wua.resolve(strict=True));os.environ['PYTHONUTF8']='1'
 args.out.mkdir(parents=True,exist_ok=False);os.chdir(args.out)
 inp=json.loads((kit/'inputs.json').read_text())
 zz=None if v3.is_dir()else zipfile.ZipFile(v3)
 for k,v in inp.items():
  data=(v3/k).read_bytes()if zz is None else zz.read(k)
  assert hx(data)==v,'Expected the release copy of '+k
  path=Path('prior')/k;path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(data)
 if zz:zz.close()
 if host.suffix.lower()=='.zip':
  with zipfile.ZipFile(host)as z:
   f,=[s for s in z.namelist()if s.endswith('romfs/nativeNX/arc/enemy/ems044_00.arc')]
   Path('ems044_00.arc').write_bytes(z.read(f))
 else:shutil.copyfile(host,'ems044_00.arc')
 for var in ('V3_ROOT','ZAMITE'):os.environ.pop(var,None)
 with Path('Validation.txt').open('w',encoding='utf-8')as report:
  for f in ['match','gi4','clutch4','checkmatch','newreview']:
   print('Running',f,flush=True)
   subprocess.run([sys.executable,'-u',str(kit/(f+'.py'))],check=True,stdout=report)
  assert {f.relative_to(base).as_posix()for f in base.rglob('*')if f.is_file()}==set(inp)|{gpath}
  out=Path('Gigginox-G2-v3-to-v4.zip')
  manifest={}
  with zipfile.ZipFile(out,'w')as z:
   for k in sorted(set(inp)|{gpath}):
    data=(base/k).read_bytes();meta=zipfile.ZipInfo(k,(2026,1,1,0,0,0));meta.external_attr=0o100644<<16
    z.writestr(meta,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
    manifest[k]={'v3':inp.get(k),'v4':hx(data)}
  with zipfile.ZipFile(out)as z:
   assert z.testzip()is None and len(z.namelist())==5
   for k,hashes in manifest.items():assert hx(z.read(k))==hashes['v4']
  Path('upgrade.json').write_text(json.dumps(manifest,indent=2))
  print('PASS All five ZIP members verified by CRC and SHA-256.',file=report)
 print('Built',out.resolve())
if __name__=='__main__':main()
