from fields import *
import scene,climate
z=zipfile.ZipFile('Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
for a in (6,7,8):
 Path(f'scratch/sp5/a{a:02}.arc').write_bytes(climate.daylight(a,scene.scene(a,lambda n:z.read(ROOT+NX+n),True)))
