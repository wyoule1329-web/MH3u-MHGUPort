from fields import *
from tour import HERDS
from gather import pop
def obstacles(a,p):
 t,i,att=geom(a,True)
 cm=(att[i,0]&65535)!=0x3f
 points=t[cm]
 seg=points[:,[0,1,2]];tail=points[:,[1,2,0]]
 u=(seg[:,:,1]>p[1]+80)!=(tail[:,:,1]>p[1]+80)
 k=seg[u];v=tail[u]-k
 coords=(k+v*((p[1]+80-k[:,1])/v[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
 b=coords[:,0];e=coords[:,1]-b
 dist=np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
 return min(dist,default=999)
for u,d,p,r,h,to,yaw in paths(ELF.read_bytes()):
 dist=obstacles(d,np.array(to))
 if dist<85:print('arrival',DISPLAY[u],DISPLAY[d],round(dist))
for label,(em,coords) in HERDS.items():
 for x,z in coords:
  a=DISPLAY.index(label);p=np.array([x,floor(a,(x,0,z)),z]);dist=obstacles(a,p)
  if dist<170:print('small',label,x,z,round(dist))
fs,rs=pop()
for a in range(12):
 for k,row in enumerate(fs[a]):
  p=np.frombuffer(row,'<f4',3,4)
  dist=obstacles(a,p)
  if dist>240: continue
  print('fixed',DISPLAY[a],k,int(dist),p.round())
