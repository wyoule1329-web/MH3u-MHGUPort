from magma import *
import re
for a in [3,4,5,6,7,8,9,10]:
 print('Room',a,DISPLAY[a])
 for j,(_,nm,key,bl,p,n,uv,c,i) in enumerate(scene.cafe_meshes(a,True)):
  k=key.split('/')[-1].split('-')[-1]
  if not re.match({3:'naguma|magma|yougan',4:'b(31|00|36|32|08|03)',5:'maguma|jimenF',6:'b(19|12|31)',7:'00|02|b35',8:'b(06|17)|maguma|sibuki',9:'08|kakou|10|11',10:'b(17|06)|naguma'}[a],k):continue
  fmt=lambda v:','.join(str(round(x/100)) for x in v)
  print(j,k[:-3],int(bl),len(p),fmt(p.min(0)),fmt(p.max(0)),np.ptp(uv,axis=0).round(2),c.mean(0).round().astype(int))
