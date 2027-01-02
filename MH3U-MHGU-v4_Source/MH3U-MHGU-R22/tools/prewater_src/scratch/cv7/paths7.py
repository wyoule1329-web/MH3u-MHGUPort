from route import *
pts=dict(S=(0,3450),W=(-1460,1550),C=(0,125),E=(1850,1550),NE=(1680,286),SE=(1740,3200),SW=(-1190,3250),N=(-1120,-1950),NW=(-1200,-850),M=(-1140,430),J=(-960,-950))
def test(path):
 path=[lanes.snapped(4,(pts[k][0],0,pts[k][1])) if k in pts else ps[int(k)]for k in path.split()]
 for p,q in zip(path,path[1:]+path[:1]):
  print(coord(p),round(p[1]),'to',coord(q),round(space(p,q)),nav.visible(4,p,q),lanes.clear(4,p,q,50),round(nav.obstacles(4,p)))
pts.update({'W':(-1250,1550),'A':(1690,2120),'B':(1120,600),'C':(840,400),'D':(1890,2260),'T':(-1160,750),'U':(-1210,1600),'V':(-1150,-1750),'J':(-880,-905)})
for path in ['12 W M 11 M W','8 7 M J M 7','9 D 18 B 1 19','13 A 14 C 1','10 D 18 C','8 U T J T U','27 12 7 23 19 11 V 31 V 11 19 23 7 12']:test(path)
for n,b in r.items():
 if n.startswith('enemy/area_patrol/cv42_'):
  for o in v.stage5(b):
   if o['mAreaNo']==4:print(n, v.arr(o,'mAreaDataArray')[0])
