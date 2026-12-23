from route import *
pts=dict(S=(0,3450),W=(-1460,1550),C=(0,125),E=(1850,1550),NE=(1680,286),SE=(1740,3200),SW=(-1190,3250),N=(-1120,-1950),NW=(-1200,-850),M=(-1140,430),J=(-960,-950))
def test(path):
 path=[lanes.snapped(4,(pts[k][0],0,pts[k][1])) if k in pts else ps[int(k)]for k in path.split()]
 for p,q in zip(path,path[1:]+path[:1]):
  print(coord(p),round(p[1]),'to',coord(q),round(space(p,q)),nav.visible(4,p,q),lanes.clear(4,p,q,50),round(nav.obstacles(4,p)))
for path in ['8 S 9 S','12 S 13 SE E NE 15 M W','16 SW S 17 SE E NE 19 M W','20 W J','27 W 11 N 31 N 29 11 W','E 10 S 8 W 11 W','1 M W 4','27 20 4 S 10 25 10 S 4 20']:test(path)
print([(k,v.FAM[k])for k in v.H if 4 in v.links(k)])
for n,b in r.items():
 if n.startswith('enemy/area_patrol/cv42_'):
  for o in v.stage5(b):
   if o['mAreaNo']==4:print(n, o['mIndex'],v.arr(o,'mAreaDataArray')[0].keys())
