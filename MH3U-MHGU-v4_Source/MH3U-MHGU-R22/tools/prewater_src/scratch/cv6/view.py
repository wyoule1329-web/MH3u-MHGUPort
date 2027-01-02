from inspect6 import *
import compare,sys
for a,views in [(6, [((751,298,1168),310,-.22),((-420,225,790),347,-.38)]),(3,[((8100,274,3850),10,.19)])]:
 for k in sys.argv[1:]:
  path='CoastalVolcanoV5.zip' if k=='5' else 'Coastal-Volcano-v6/build/CoastalVolcanoV6.zip'
  ms=compare.load(a,zipfile.ZipFile(path).read(ROOT+NX+f'arc/stage/m42d/a{a:02}.arc'))
  for j,(p,angle,pitch)in enumerate(views):
   im=compare.render(ms,p,angle,pitch,(610,340))
   im.save(f'scratch/cv6/v{k}-{a}-{j}.jpg',quality=94)
