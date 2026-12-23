from table3 import *
import tower
p=Path('scratch/3u')
r=lambda path:z.read(ROOT+path)
for i in (1,0):
 a=r(tower.STAGE.replace('39d','34d')+'a01.arc')
 b=tower.scene(p,a) if i else tower.scene(p,r(tower.STAGE.replace('39d','34d')+'a00.arc'),a)
 Path('scratch/v3%d.arc'%i).write_bytes(b)
print('common',len(tower.common(p,r)))
print('hud',len(tower.hud(p,r)))
