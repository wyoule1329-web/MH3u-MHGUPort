import sys,struct,zipfile,collections
from pathlib import Path
sys.path[:0]=['Lucent-v4/src','scratch']
from port import arc,ROOT,NX
from three import arc3,pull,files
z=zipfile.ZipFile('Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
read=lambda n:z.read(ROOT+NX+n)
ids=sorted([int(k[-11:-4]) for k in z.namelist() if '/loc/quest/questData/questData_' in k and k.endswith('.ext')])
def ex(n):return read(f'loc/quest/questData/questData_{n:07}.ext')
def title(n):return read(f'eng/quest/questData/questData_{n:07}_eng.gmd').split(b'\0')[-8].decode()
def st(a,area=None):return list(arc3(pull(f'arc/stage/m{a:02}/m{a:02}'+('' if area is None else 'a%02d'%area)+'.arc')))
if __name__=='__main__':
 for n in ids:
  if 'tour' in title(n).lower() or 'harvest' in title(n).lower() or (11095<=n<=11165):print(n,ex(n)[18:21].hex(),title(n))
 for i in [28,29,30,31,32,33,34,35,36,37,38]:
  paths=[n for n in z.namelist() if 'arc/stage/m%02dd/a'%i in n]
  print(i,len(paths),paths[-1].split('/')[-1])
 for a in [1,2,3,4,5,12]:
  print(a,st(a)[0][0],next(n for n,t,b in st(a,1) if t==0x58a15856))
