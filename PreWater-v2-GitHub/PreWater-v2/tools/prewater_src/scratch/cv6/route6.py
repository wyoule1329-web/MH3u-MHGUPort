from debugshore import *
z=zipfile.ZipFile('Coastal-Volcano-v6/build/CoastalVolcanoV6.zip')
ledges(list(arc(z.read(ROOT+COM))),np.array([8236.,98.,3160.]),np.array([8935.,400.,350.]),2100.,2100.)
a=3
w,i,att=geom(a,True)
for j in (6,7):
 for tri in w[i==j]:
  if min(tri[:,0])<8650 and max(tri[:,0])>8250 and (min(tri[:,1])<580):print(j, tri.round(0).astype(int).tolist())
