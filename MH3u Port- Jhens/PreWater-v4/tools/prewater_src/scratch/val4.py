from check4 import *
import repair as r,test4
files={k:Path('scratch/'+v+'.arc').read_bytes() for k,v in zip([r.CAMP,r.ARENA,r.COMMON,r.EM],['v40','v41','com4','mon4'])}
old=lambda n:z.read(ROOT+n)
read=lambda n:files[n] if n in files else old(n)
import traceback
for fn,args in [(test4.tail,[read,old]),(test4.camp,[read,old]),(test4.weather,[read]),(test4.geo.check,[read])]:
 try:fn(*args)
 except Exception:traceback.print_exc()
