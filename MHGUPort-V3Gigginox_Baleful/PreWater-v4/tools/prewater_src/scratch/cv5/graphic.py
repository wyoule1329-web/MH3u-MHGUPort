from find import *
from port import arc
import tex
from PIL import Image
d=Path('scratch/cv5')
for n,t,b in arc(Path('scratch/gu/nativeNX/eng/arc/resident_eng.arc').read_bytes()):
 if t==0x241f5deb and any(x in n for x in ['questCounter','load','lobby','cmn_micon']):
  im=Image.fromarray(tex.decode(b));print(n,im.size)
  im.thumbnail((430,300));im.save(d/(n.split('/')[-1]+'.png'))
for ver in ('sd','hd'):
 b=read('mhgu_de/micon_'+ver+'.tex');im=Image.fromarray(tex.decode(b));print(ver,im.size)
 im.thumbnail((490,350));im.save(d/(ver+'.png'))
