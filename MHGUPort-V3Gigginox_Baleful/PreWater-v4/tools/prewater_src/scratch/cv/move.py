from explore import *
import coast,mapui
bb=v8.read(ROOT+'exefs/subsdk1')
new=coast.patch(bb,mapui.images()[0])
with zipfile.ZipFile('scratch/cv/combined.zip','w') as out:
 for n in v8.namelist():
  out.writestr(n,new if n==ROOT+'exefs/subsdk1' else v8.read(n))
