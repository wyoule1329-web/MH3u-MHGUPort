from place import *
import scene,compare
from fields import *
raw=list(scene.cafe_meshes(0))
def desc():
 for j,r in enumerate(raw):
  _,name,path,blend,p,n,uv,c,ix=r
  points=p[np.unique(ix)]
  near=np.minimum(*[np.linalg.norm(points-[x,72,z],axis=1)for x,z in [(51,-80),(-1505,-1)]])
  if near.min()<270 or re.search('hako|box|camp|kage|shadow',path):
   print(j,name[:9],path.split('/')[-1].replace('m05a00d-t-',''),blend,'d',int(near.min()),'bounds',points.min(0).round().astype(int),points.max(0).round().astype(int),'alpha',c[:,3].min(),c[:,3].max())
if __name__=='__main__':
 desc()
 for n,t,b in rows(CAMP):
  if t==gusdl.T_SDL:print(n,[(name,[k for k in tr][:10] if len(b)<2000 else '')for _,name,_,tr in gusdl.objects(gusdl.parse(b))][:14])
