"""Regenerate this incremental mod from the user's Wii U source and v6 files."""
from pathlib import Path
import os, argparse, zipfile, json, contextlib
def source(p,member):
 if p.is_dir():return (p/member).read_bytes()
 with zipfile.ZipFile(p)as z:
  if z.namelist().count(member)!=1:raise ValueError('Expected a single '+member)
  return z.read(member)
def main():
 if not __debug__:raise RuntimeError('Run with assertions enabled.')
 p=argparse.ArgumentParser()
 p.add_argument('--v6',type=Path,required=True,help='Installed v6 folder or the v5-to-v6 update ZIP')
 p.add_argument('--v5',type=Path,help='v4-to-v5 ZIP containing subsdk1, if using the v6 update ZIP')
 p.add_argument('--wua',type=Path,required=True)
 p.add_argument('--out',type=Path,required=True)
 p.add_argument('--preview',action='store_true')
 a=p.parse_args()
 os.environ['GIGGI_WUA']=str(a.wua.absolute())
 from restore7 import inputs,restore,late_skin,BOSS_SHA,MODULE_SHA,NS,bpath,read,build,hx
 from verify7 import verify_code,verify_maps
 src={bpath:source(a.v6,bpath),NS:source(a.v5 or a.v6,NS)}
 if hx(src[bpath])!=BOSS_SHA or hx(src[NS])!=MODULE_SHA:raise ValueError('This is not the stock v6 installation. No files written.')
 v,old=read(src[bpath]);assert v==17
 native=inputs()
 patched=restore(old,native)
 files={bpath:build(patched,6),NS:late_skin(src[NS])}
 a.out.mkdir(parents=True,exist_ok=False)
 out=a.out/'Gigginox-G2-v6-to-v7.zip'
 with zipfile.ZipFile(out,'x')as z:
  for k,d in files.items():
   info=zipfile.ZipInfo(k,(2026,1,1,0,0,0));info.external_attr=0o100644<<16
   z.writestr(info,d,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(out)as z:
  assert z.testzip()is None and list(files)==z.namelist()
  stored={k:z.read(k)for k in files}
  assert stored==files
  ver,final=read(stored[bpath]);assert ver==17 and final==patched
 with (a.out/'Verification.txt').open('w') as f,contextlib.redirect_stdout(f):
  print('Gigginox G2 v7 / The Creeping Venom\nFile checks and CPU simulation. No live Suyu hunt was run.\n')
  verify_maps(old,final,native)
  states=verify_code(src[NS],stored[NS])
  if a.preview:
   from render7 import preview
   preview(old,final,states,a.out)
   print('PASS Preview generated from the saved model, using the normal, enraged and recovered groups from the simulation.')
 manifest={k:{'v6':hx(src[k]),'v7':hx(stored[k])} for k in files}
 (a.out/'upgrade.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print((a.out/'Verification.txt').read_text())
 print(out.name,hx(out.read_bytes()),out.stat().st_size,'bytes')
if __name__=='__main__':main()
