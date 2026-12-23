"""Sandy Plains. Scenery numbers 9 and 7 correspond to player areas 7 and 9."""
from pathscan import *
from combat import sandloot
import shore,math,itertools
shore.GU=gu
assert sp.DISPLAY[9]==7 and sp.DISPLAY[7]==9
FMT='<3fIHHfhBBI'
def packet(p):
 return int.from_bytes(struct.pack('<3f',*p),'little')
def unpack(p):return struct.unpack('<3f',p.to_bytes(12,'little'))
def at(b,points):
 root=xfs.parse(b);changes=0
 assert xfs.build(b,root)==b
 for o in xfs.walk(root):
  if o.get('mMapNo')!=5:continue
  if o.get('mAreaNo')==7 and o['mIndex'] in points:
   ps=o['mAreaDataArray']['mpArray']
   if not isinstance(ps,list):ps=[ps]
   route=points[o['mIndex']]
   assert len(ps)==len(route)
   for row,p in zip(ps,route):
    row['mPointPos']=packet(p)
    if sf(row['mRadius'])>300:row['mRadius']=u(struct.pack('<f',300),0)
    changes+=1
  if o.get('mAreaNo')==9:
   for row in xfs.walk(o):
    if 'mPointPos' in row:
     pos=row['mPointPos']
     row['mPointPos']=packet(lower(unpack(pos)))
     changes+=pos!=row['mPointPos']
 if not changes:return b
 d=xfs.build(b,root);assert xfs.parse(d)==root
 return d

def net():
 r=Room(stage(),40,7);ns=waypoint.parse(stage()[ww(7)])['nodes']
 ps=r.pts.copy();assert len(ps)==37
 assert r.line(ps[16],ps[27])==0
 # Keep all existing links and portal endpoints. Add direct sightlines
 # through the open side of the ridge, also for an arrival from the south.
 links={tuple(sorted((i,j)))for i,node in enumerate(ns)for j,*_ in node['links']}
 for x,z in [(-2240,1240),(400,-1400),(-2960,-2360),(-3120,1400)]:
  ps.append(r.point(r.idx(np.array([x,z]))))
 shared=[13,14,15,37,38,39,40]
 for i,j in itertools.combinations(shared,2):
  if math.dist(ps[i],ps[j])<4950:links.add((i,j))
 for j in [8,9,10,11,12,16,17,19,20,25,27,29]:
  for i in sorted(shared,key=lambda i:math.dist(ps[i],ps[j]))[:2]:
   if r.line(ps[i],ps[j])>=500:links.add(tuple(sorted([i,j])))
 for i,j in links:assert r.line(ps[i],ps[j])>=400,(i,j,r.line(ps[i],ps[j]))
 # Each patrol segment, and a movement from it to a portal, must
 # be crossable even if the AI chooses to bypass graph search.
 def route(ids):return [ps[i] for i in ids]
 defa={0:route([13,15,40,38]),1:route([38,13,37,14]),30:route([15,40,37,38,39]),51:route([13])}
 sn=route([14,15,37])
 routes=list(defa.values())+[sn,route([13,14,15,37]),route([38,14,39,13,37])]
 for path in routes:
  for p,q in itertools.combinations(path,2):assert r.line(p,q)>900
  for p in path:
   for j in range(25,31):assert r.line(p,ps[j])>=400
 for p in sn:
  for theta in np.linspace(0,math.tau,36,endpoint=False):
   q=p+[300*math.cos(theta),0,300*math.sin(theta)]
   for j in (27,28,29,30):assert r.line(q,ps[j])>=400,(q,j)
 linked={0}
 while True:
  more=linked|{k for e in links if any(i in linked for i in e)for k in e}
  if more==linked:break
  linked=more
 assert len(linked)==len(ps)
 way=waypoint.build(waypoint.make([tuple(p) for p in ps],sorted(links)))
 assert waypoint.build(waypoint.parse(way))==way
 print('Displayed Area 9:',len(ps),'connected nodes,',len(links),'edges at least 400 units clear. 432 Sand Barioth patrol-offset to exit checks.')
 return way,{'_map05':defa,'em056_00_m32':{0:routes[-2]},'em093_00_m32':{127:routes[-1]}},sn

@lru_cache(None)
def layers():
 v,m,g=xyz(room(9,'a-g00'))
 v0,m0,a=sp.geom(9)
 assert np.array_equal(v,v0) and np.array_equal(m,m0)
 assert np.where(a[:,1]==2)[0].tolist()==[2,8,13] and np.where(a[:,1]==4)[0].tolist()==[0]
 return v[m==0],v[np.isin(m,[2,8,13])]
def lower(p):
 x,y,z=p
 sheet,bed=layers()
 top=sp.vertical(sheet,x,z)
 if not len(top) or min(abs(top-y))>1.:return tuple(p)
 hts=sp.vertical(bed,x,z)
 if not len(hts):return tuple(p)
 new=min(hts,key=lambda h:abs(y-h))
 if new>=y-.1 or y-new>72:return tuple(p)
 return x,float(new),z
def shallow(b):
 s=sbc.parse(b)
 g=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
 assert (g[[0,2,8,13],2]==1).all()
 g[[0,2,8,13]]=shore.groups(8,0,'g')[[6,1,1,1]]
 s['groups']=g.astype('<u4').tobytes()
 b2=sbc.write_gu(s)
 t,i,h=xyz(b2)
 assert sum(h[i,2]==4)==99 and sum(h[i,2]==2)==351
 assert sbc.parse(b2)['tris']==s['tris'] and sbc.parse(b2)['verts']==s['verts']
 return b2

def floorpoints(b):
 ps=list(struct.iter_unpack(FMT,b[12:]))
 new=[(*lower(p[:3]),*p[3:]) for p in ps]
 return b[:12]+b''.join(struct.pack(FMT,*p)for p in new)
def floorway(b):
 ns=waypoint.parse(b)['nodes']
 edges={tuple(sorted((i,j))) for i,q in enumerate(ns)for j,*_ in q['links']}
 pts=[lower(n['pos'])for n in ns]
 assert all(lower(p)==p for p in pts)
 return waypoint.build(waypoint.make(pts,sorted(edges)))

def combined():
 way,routes,sn=net()
 def patch(k,t,b):
  if k==ww(7):return way
  if k==ww(9):return floorway(b)
  if k==pp(9):return floorpoints(b)
  if k.endswith('m05a09d-a-g00'):return shallow(b)
  if k.startswith('enemy/area_patrol/'):return at(b,routes.get(k.split('/')[-1],{}))
  return b
 def boss(k,t,b):
  if k.endswith('hagi_s4_em042_00'):return sandloot(b)
  if k.endswith('/area_patrol/em042_00'):return at(b,{127:sn})
  return b
 return {M40:replace(M40,patch),SAND:replace(SAND,boss)}
if __name__=='__main__':combined()
