"""Run from the source directory with a v5 ZIP or existing v5 mod folder."""
from paths4 import *
from brood6 import upgrade
from check6 import verify
import json,sys,argparse,contextlib
def main():
 if not __debug__:raise RuntimeError('Enable Python assertions.')
 parser=argparse.ArgumentParser()
 parser.add_argument('--v5',type=Path,required=True)
 parser.add_argument('--out',type=Path,required=True)
 parser.add_argument('--preview',action='store_true')
 args=parser.parse_args()
 if args.v5.is_dir():
  old=(args.v5/bpath).read_bytes()
 else:
  with zipfile.ZipFile(args.v5) as z:
   if z.namelist().count(bpath)!=1:raise SystemExit('Expected a v5 archive with romfs at the root.')
   old=z.read(bpath)
 if hx(old)!='1c9c6d6eb1c28721556cd23194bf3d346d117814d37190a85e2616b3dc67ea06':
  raise SystemExit('This boss archive differs from the released v5 file. No update written.')
 args.out.mkdir(parents=True,exist_ok=False)
 version,reference=read(old)
 assert version==17
 modified=upgrade(reference.copy())
 boss=build(modified,6)
 name='Gigginox-G2-v5-to-v6.zip'
 dest=args.out/name
 info=zipfile.ZipInfo(bpath,(2026,1,1,0,0,0));info.external_attr=0o100644<<16
 with zipfile.ZipFile(dest,'x') as z:
  z.writestr(info,boss,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(dest) as z:
  assert z.namelist()==[bpath] and z.testzip() is None
  ver,stored=read(z.read(bpath))
  assert ver==17 and stored==modified
 with (args.out/'Verification.txt').open('w') as log,contextlib.redirect_stdout(log):
  print('Gigginox G2 v6 / Offline checks on the packaged boss archive. No emulator hunt was run.\n')
  verify(reference,stored)
  if args.preview:
   from render6 import preview
   preview(stored,args.out)
 (args.out/'upgrade.json').write_text(json.dumps({bpath:{'v5':hx(old),'v6':hx(boss)}},indent=2)+'\n')
 print((args.out/'Verification.txt').read_text())
 print(name,hx(dest.read_bytes()))
if __name__=='__main__':main()
