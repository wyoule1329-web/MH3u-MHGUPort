from inspect6 import *
from navigation import obstacles
t,i,att=geom(3)
x0,z0=8236,3160
for z in range(3200,1299,-100):
 vals=[]
 for x in range(7600,9301,100):
  ys=[]
  for i0 in (0,2,3,4,6,7,10,12,14,15):
   y=vertical(t[i==i0],x,z)
   if y.size:ys.append((i0,int(max(y))))
  vals.append(' '.join([str(y)for j,y in ys if j not in (10,12,14,15)]) or '.')
 print(z,' '.join(s.rjust(4) for s in vals))
ts,ii,aa=geom(3,True)
for j,v in enumerate(aa):
 vtx=ts[ii==j]
 if vtx.size:print(j,[hex(x) for x in v[:4]],len(vtx),ranges(vtx.reshape(-1,3)))
