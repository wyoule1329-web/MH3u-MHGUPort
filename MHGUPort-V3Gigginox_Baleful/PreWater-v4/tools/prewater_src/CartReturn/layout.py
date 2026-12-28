from info import *
from cafe import stage_init, b as cafe_elf
import sbc,math
from functools import lru_cache
# nativeCafe area initializers in the supplied Wii U executable
MAPS={38:('Tundra',4,0x21fc164,0x21fc3e4),39:('Tower 3',25,0x21fdd70,0x21fde28),40:('Sandy Plains',2,0x21fb3a4,0x21fb730),42:('Coastal Volcano',5,0x21fc64c,0x21fc91c)}
def reference(i):
 def readstage(pc):
  head,recs=stage_init(pc)
  off,v=recs[0]
  p=np.array(v[4:7])
  if i==39:p-=[10000,0,11400]
  return (*p,struct.unpack_from('>H',cafe_elf,off+34)[0])
 a,b=map(readstage,MAPS[i][2:])
 assert a==b
 return a
def tris(b):
 s=sbc.parse(b)
 v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3].astype(float)
 faces=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:10].astype(int)
 for p in s['parts']:
  _,_,k,c,o,_=p['pairs'];faces[k:k+c,:3]+=o
 attr=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
 return v[faces[:,:3]],attr[faces[:,3],0]
def axis(yaw):
 a=yaw*2*np.pi/65536
 return np.array([np.sin(a),np.cos(a)])
def distance(seg,p):
 b=seg[:,0]-p;e=seg[:,1]-seg[:,0]
 return np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
def cut(t,y):
 a=t;b=t[:,[1,2,0]]
 mask=(a[:,:,1]>y)!=(b[:,:,1]>y)
 x=a[mask];d=b[mask]-x
 return (x+d*((y-x[:,1])/d[:,1])[:,None])[:,::2].reshape(-1,2,2)
class Site:
 def __init__(self,i):
  self.i=i; self.name=MAPS[i][0]
  dat={n:b for n,t,b in rows(i)if 'a00'in n}
  self.sis=next(b for n,b in dat.items() if b.startswith(b'SIS'))
  self.pts,self.ex,self.arr,_=sections(self.sis)
  self.ff=next((*x[1:4],x[-1])for x in self.arr if x[5]==255)
  self.boxes=np.array([x[1:4:2]for x in self.pts if x[4] in (1,2)])
  self.bed=np.array([x[1:4:2]for x in self.pts if x[4]==0])
  self.ground,self.gid=tris(next(b for n,b in dat.items()if n.endswith('-g00')))
  self.wall,self.wid=tris(next(b for n,b in dat.items()if n.endswith('-w00')))
  self.ref=reference(i)
 def floor(self,p):
  h=fields.vertical(self.ground,*p)
  return min(h,key=lambda y:abs(y-self.ref[1])) if len(h) else np.nan
 def measure(self,pos):
  p=np.array(pos)
  h=self.floor(p)
  w=min(distance(cut(self.wall,h+70),p),default=9999)
  r=min(np.linalg.norm(self.boxes-p,axis=1))
  e=min(np.linalg.norm(np.array(x[1:4:2])-p)-x[-2]for x in self.ex)
  return [h,w,r,e]
def summary(site):
 print('MAP',site.name, 'bounds',site.ground.reshape(-1,3).min(0).round(),site.ground.reshape(-1,3).max(0).round(), 'walls',Counter(site.wid&65535))
 for vv in [site.ff,site.ref]:
  x,_,z,yaw=vv
  print('X,Z,yaw',x,z,round(yaw*360/65536,2))
  m=np.array([site.measure([x,z]+axis(yaw)*d)for d in range(-1200,1201,200)]).T
  for tag,row in zip('hwbe',m):print(tag,' '.join('%3.0f'%p for p in row))
if __name__=='__main__':
 for i in MAPS:summary(Site(i))
