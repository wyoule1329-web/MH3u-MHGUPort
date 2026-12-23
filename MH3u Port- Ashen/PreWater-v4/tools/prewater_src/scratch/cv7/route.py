from find7 import *
import volcanic as v, navigation as nav
from scipy.spatial import ConvexHull
r={n:b for n,t,b in arc(read(com))}
a=4
rec=lanes.records(r['stage/_point_pos/map05/m05a04'])
w=waypoint.parse(r['stage/_way_point/map05/m05a04'])
ps=np.array([n['pos']for n in w['nodes']])
def hulls():
 t,g,attr=geom(4,True)
 for mask in (1,2):
  points=t[attr[g,3]>>8==mask].reshape(-1,3)[:,::2]
  yield ConvexHull(points).equations
h=list(hulls())
def space(p,q):
 pair=np.stack([p,q])[:,::2]
 return min(float((pair@m[:,:2].T+m[:,2]).min(0).max()) for m in h)
def routes():
 for n,b in r.items():
  if n.startswith('enemy/area_patrol/cv42_'):
   for o in v.stage5(b):
    if o['mAreaNo']==4:
     yield int(n[-3:]),np.array([struct.unpack('<3f',pt['mPointPos'].to_bytes(12,'little'))for pt in v.arr(o,'mAreaDataArray')])
def coord(p):return '/'.join(str(round(c))for c in p[::2])
if __name__=='__main__':
 print('Patrol routes')
 for m,pts in routes(): print(m, ' '.join([coord(p)+'('+str(round(space(p,q)))+')'for p,q in zip(pts,np.roll(pts,-1,axis=0))]))
 print('Departure lanes')
 for p in rec:
  if p[3]==10:continue
  print(p[3],(DISPLAY[p[8]] if p[8] else '-'),p[5],coord(p[:3]),round(space(p[:3],p[:3])))
 for n in w['nodes']:
  j=n['id'];print(j,coord(ps[j]),round(space(ps[j],ps[j])),[str(i)+':'+str(round(space(ps[i],ps[j])))for i,*_ in n['links'] if i>j])
 for m in v.H:
  if a in v.links(m):
   print(m,v.H[m][1], "start" if v.H[m][2]==a else "",[DISPLAY[x]for x in v.links(m)[a]])
 for q,m in v.QIDS.items():
  if v.H[m][2]!=a:continue
  p=struct.unpack_from('<3f',next(arc(read(f'loc/arc/quest/q{q:07}.arc')))[2],20)
  print(q,p,space(p,p))
 print('gates',[(DISPLAY[b],coord(p),round(r))for u,b,p,r,*_ in paths(ELF.read_bytes()) if u==4])
