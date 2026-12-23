import sys
sys.path[:0]=['MH3U-Port','scratch/de/tools']
import port,tex
from pathlib import Path
import zipfile,struct,collections
z=zipfile.ZipFile('MH3U-Port/build/MH3U-Port-fixed.zip')
def get(p):return z.read(port.ROOT+port.NX+p)
def show(f):
 for name,kind,b in port.arc(f):
  if kind==0x241f5deb:
   h=tex.parse(b)
   print(name.split('/')[-1],h['width'],h['height'],h['fmt'])
if __name__=='__main__':
 for i in [0,4]:
  f=Path('scratch/gu/nativeNX/arc/enemy/em037_0%d.arc'%i).read_bytes()
  show(f)
  print([(name,hex(kind),len(b)) for name,kind,b in port.arc(f) if 'attack' in name.lower() or 'shell' in name.lower()][:12])
 show(get('arc/stage/m34d/a01.arc'))
