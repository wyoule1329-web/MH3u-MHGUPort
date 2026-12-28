"""Build in a new working directory from local copies of the four supplied inputs."""
from pathlib import Path
import os,sys,argparse,shutil,subprocess,zipfile,hashlib
from arcpack import read
def run():
 if not __debug__:raise SystemExit('Please run with Python assertions enabled')
 p=argparse.ArgumentParser(description=__doc__)
 for opt in ('v4','jhen','rom','wua'):p.add_argument('--'+opt,type=Path,required=True)
 p.add_argument('--khezu',type=Path,help='Only needed for the reduced MHGU reference ZIP')
 p.add_argument('--out',type=Path,default=Path('gigginox-build'))
 args=p.parse_args()
 scripts=Path(__file__).resolve().parent
 for opt in ('v4','jhen','rom','wua'):
  f=getattr(args,opt).resolve(strict=True)
  os.environ['GIGGI_'+opt.upper()]=str(f)
 if args.khezu:args.khezu=args.khezu.resolve(strict=True)
 args.out.mkdir(parents=True,exist_ok=False);os.chdir(args.out)
 Path('base').mkdir()
 def resource(path,data,checksum):
  assert hashlib.sha256(data).hexdigest()==checksum,'Wrong version of '+path
  Path('base',path).write_bytes(data)
 with zipfile.ZipFile(os.environ['GIGGI_JHEN'])as j:
  ips='FB08F1D20FD1204FE7070672777F869B.ips'
  resource('subsdk1',j.read('Patch/exefs/subsdk1'),'7df42253189543950334b0e97fe6ffd7c92077f3bbc1adeee41423f4c59b7a49')
  resource(ips,j.read('Patch/exefs/'+ips),'718311ebb2b1ea37757fc31d6b760e54f11f54943a3d31b9fb45172b1c69d319')
 with zipfile.ZipFile(os.environ['GIGGI_ROM'])as z:
  def rom(k):
   path,=[n for n in z.namelist() if n.endswith('romfs/nativeNX/'+k)]
   return z.read(path)
  resource('khezu.arc',args.khezu.read_bytes() if args.khezu else rom('arc/enemy/em003_00.arc'),'843008fe1231d511767b33a9f2067047b4ecb773adb48e870547801550b9b06d')
  group,=[d for k,t,d in read(rom('loc/arc/village/common.arc'))[1] if k=='quest\\quest_group']
  Path('quest_group.dat').write_bytes(group)
 os.environ['PYTHONUTF8']='1'
 with open('Verification.txt','w',encoding='utf-8')as log:
  for name in ('motion','actor','hunt','gear','outfit','icon','hooks','checks','placement','armorcheck','materialcheck','validate','v3check','audit3','release'):
   print('Running',name,flush=True)
   out=subprocess.run([sys.executable,'-u',str(scripts/(name+'.py'))],check=True,stdout=subprocess.PIPE).stdout.decode('utf-8')
   if name in ('checks','placement','armorcheck','materialcheck','validate','v3check','audit3','release'):
    log.write(out);log.flush()
   print(out.strip() if name!='hooks' else 'Patched the v6 module.')
 print('Build written to',Path.cwd())
if __name__=='__main__':run()
