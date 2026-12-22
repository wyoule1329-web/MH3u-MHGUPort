from v4 import *
import inspect
from navigation import obstacles
exec(inspect.getsource(obstacles).replace('t[cm]','t').replace('def obstacles','def clearance').replace('+80','+55'),vars(fields))
def check(route):
 out=[]
 for x,z in route:
  y=fields.floor(0,(x,0,z))
  out.append(np.array([x,y,z]))
 for j,p in enumerate(out):
  path=np.linspace(out[max(0,j-1)],p,24)
  print('pos',p.round(1),'clearance',round(fields.clearance(0,p)),'segment',round(min(fields.clearance(0,x) for x in path)),'floor error',round(max(abs(fields.floor(0,x)-x[1])for x in path)))
if __name__=='__main__':check([(-245,310),(-413,618),(-305,965),(-133,1230),(60,1570),(225,2000)])
