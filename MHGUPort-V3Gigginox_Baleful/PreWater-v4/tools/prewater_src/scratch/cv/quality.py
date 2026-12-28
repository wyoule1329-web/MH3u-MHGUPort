from walk import *
import tour,gather
for a,v in tour.wildlife().items():
 for gu,num,link,mode,state,x,y,z,yaw in v:
  print(DISPLAY[a],dict(tour.SPECIES.values())[gu], num,state,round(y-floor(a,(x,y,z))),round(obs(a,np.array([x,y,z]))))
for a,(fs,rs) in enumerate(zip(*gather.pop())):
 for b in [f[4:] for f in fs]+[x for cs,opts in rs for x in cs]:
    p=np.array(struct.unpack_from('<3f',b));r,h=struct.unpack_from('<ff',b,12)
    dist=min([np.linalg.norm((p-np.array(q))[::2])-sz for u,v,q,sz,_,_,_ in paths(e) if u==a and abs(p[1]-q[1])<1200]or[3000])
    if dist<300 or obs(a,p)<85 or abs(floor(a,p)-p[1])>40:print('gather',DISPLAY[a],p.round(),round(obs(a,p)),r,h,round(dist))
print(list(gather.fixed((CAFE/'pop/m005_000000_c_pop.pop').read_bytes())))
