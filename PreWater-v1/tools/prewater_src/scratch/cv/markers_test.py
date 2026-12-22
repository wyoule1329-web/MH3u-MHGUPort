from fields import *
import gather,tour,mapui
z,imgs=mapui.images()
for a in range(COUNT):
 fs,rs=[x[a] for x in gather.pop()]
 pts=[struct.unpack_from('<3f',b,4) for b in fs]+[struct.unpack_from('<3f',b) for coords,t in rs for b in coords]+[v[5:8] for v in tour.wildlife().get(a,[])]
 if pts:
  sc,x,y=z[a];proj=(np.array(pts)[:,::2]*sc*128/10000+np.array([x,y])*2+128).round().astype(int)
  print(DISPLAY[a],[(int(i),int(j)) for i,j in proj if imgs[a][j,i,3]<64])
