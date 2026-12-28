from inspectstage import *
for st in [8,3]:
 for a in ([3,4,5,7,9,10] if st==8 else [4,7,8,9]):
  v,g,att=(getground(st,a) if st==8 else geom(a))
  print(st,a)
  for k in np.unique(att[:,2]):
   if st==8 and not int(k)&0x1040:continue
   ts=v[att[g,2]==k];c=ts.mean(1)
   if not len(c):continue
   print(hex(int(k)),len(c),np.round(np.percentile(c[:,1],[10,50,90])).astype(int),np.round(np.percentile(np.linalg.norm(c[:,[0,2]],axis=1),[10,50,90])).astype(int))
