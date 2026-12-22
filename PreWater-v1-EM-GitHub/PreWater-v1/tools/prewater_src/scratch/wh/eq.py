from an import *
from PIL import Image,ImageDraw
import re,subprocess
wua=next(Path('scratch').glob('*.wua'))
lst={n.split('nativeCafe/')[-1]:n for r in Path('scratch/wualist').read_text().splitlines() if 'nativeCafe/'in(n:=r.split('\t')[0])}
def extract(p):
 dst=Path('scratch/3u')/p
 if not dst.exists():
  dst.parent.mkdir(parents=True,exist_ok=True)
  out=subprocess.check_output(['scratch/wua',wua,lst[p]])
  dst.write_bytes(out)
 return dst
def get(m):return f'arc/player/mod/m/pl{m:03}/m_body{m:03}.arc'
def weapon(i,j):return f'arc/weapon/mod/w{i:02}/w{i:02}_{j:02}.arc'
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 for kind,paths in [('body',[get(j)for j in range(240)]),*[(str(i),[weapon(i,j)for j in range(1,101)])for i in [1,2,7,10]]]:
  paths=[n for n in paths if n in lst]
  with ThreadPoolExecutor(4)as e:list(e.map(extract,paths))
  if not paths:continue
  im=Image.new('RGB',(10*80,96*((len(paths)+9)//10)));d=ImageDraw.Draw(im)
  for k,p in enumerate(paths):
   rows=[(n,b)for n,t,b in cafe_arc(extract(p)) if t==TEX and b[13] in (11,12) and '_BM'in n and 'env' not in n]
   x,y=k%10*80,k//10*96
   d.text((x,y),p.split('.')[0][-3:],'white')
   if not rows:continue
   img=Image.fromarray(cafe_tex(max(rows,key=lambda a:len(a[1]))[1])).convert('RGB')
   im.paste(img.resize((80,80)),(x,y+16))
  im.save('scratch/wh/'+kind+'.jpg',quality=91)
  print(kind,len(paths),flush=True)
