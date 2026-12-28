from check4 import *
import repair
cafe=Path('scratch/3u')
old=lambda n:z.read(ROOT+n)
sky=repair.sky_texture(list(cafe_arc(cafe/'arc/stage/m25/m25a01.arc')))
base=tower.STAGE.replace('39d','34d')
arena=old(base+'a01.arc')
def build():
 for i in [0,1]:
  data=tower.scene(cafe,old(base+f'a0{i}.arc'),None if i else arena,read=old,skydata=sky)
  Path(f'scratch/v4{i}.arc').write_bytes(data)
if __name__=='__main__':
 build()
 monster=repair.tail(read(em),Path('scratch/gu/nativeNX'))
 Path('scratch/mon4.arc').write_bytes(monster)
