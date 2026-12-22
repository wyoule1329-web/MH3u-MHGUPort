from ivory_test import *
import sys
PART1='NoSwim-Ivory-1-Weapons.zip'
PART2='NoSwim-Ivory-2-Profiles.zip'
def readback(root):
 files={}
 for name in (PART1,PART2):
  with zipfile.ZipFile(root/name)as z:
   assert z.testzip()is None
   for p in z.namelist():
    assert p not in files
    files[p]=z.read(p)
 return files
if __name__=='__main__':
 root=Path(sys.argv[1])if len(sys.argv)>1 else Path.cwd()
 out=make()
 write_zip(root/PART1,{n:b for n,b in out.items()if n!=f.SUB})
 write_zip(root/PART2,{f.SUB:out[f.SUB]})
 files=readback(root)
 assert files==out
 verify_all(files)
