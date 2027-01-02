from code9 import *
from forge9 import buildgear9
packs9=['SandyHunts-1-Core.zip','SandyHunts-2-Great-Baggi.zip','SandyHunts-3-Great-Wroggi.zip','SandyHunts-4-Rust.zip','SandyHunts-5-Sand.zip','SandyHunts-6-Equipment.zip']
def getpack(i):
 if i==1:return {f.SUB:module9(),f.IPS:ips9(),f.TUNDRA:buildgear9(),**dict(artwork()),**purple(),**hunt9(RUST),**hunt9(SAND)}
 if i==2:
  assert base(BFILE)==read(BFILE[len(NX):])
  files={BFILE:base(BFILE),NX+'mhgu_de/great_baggi.bin':base(NX+'mhgu_de/great_baggi.bin'),NX+'loc/arc/quest/q0011156.arc':base(NX+'loc/arc/quest/q0011156.arc')}
  for n,t,b in gurows(11156)[10:]:
   ext='.ext' if n.startswith('loc/quest/questData/')else '.qdl' if n.startswith('loc/')else '.gmd'
   assert base(NX+n+ext)==b
   files[NX+n+ext]=b
  return files
 if i==3:return {WFILE:pack(wrog9()[0])}
 if i in (4,5):return dict([actor9(RUST if i==4 else SAND)])
 if i==6:return dict([*armor.outfit(),*armor.weapons()])
def unpack9():
 files={}
 for dst in packs9:
  with zipfile.ZipFile(dst)as z:
   assert not z.testzip()
   for p in z.namelist():
    assert p.startswith(ROOT)and p[len(ROOT):]not in files
    files[p[len(ROOT):]]=z.read(p)
 return files
if __name__=='__main__':
 for i,dst in enumerate(packs9,1):
  if len(sys.argv)==1 or str(i)in sys.argv[1:]:
   ship.write(Path(dst),getpack(i));Path(dst).chmod(0o644)
