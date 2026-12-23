import sys
sys.path.insert(0,'Lucent-v2/src')
from tower import *
from pathlib import Path
from zipfile import ZipFile
z=ZipFile('MH3U-Port/build/MH3U-Port-fixed.zip')
read=lambda p:z.read(port.ROOT+p)
cafe=Path('scratch/3u')
if __name__=='__main__':Path('scratch/sc.arc').write_bytes(scene(cafe,read(NX+'arc/stage/m34d/a01.arc')))
