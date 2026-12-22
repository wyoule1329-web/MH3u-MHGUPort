from fields import *
from collections import defaultdict
e=ELF.read_bytes()
def floorhits(a,p):
 t,i,att=geom(a);t=t[(att[i,2]&0x8000)==0];return vertical(t,p[0],p[2])
def obs(a,p):
 t,i,att=geom(a,True)
 points=t[(att[i,0]&65535)!=0x3f]
 seg=points[:,[0,1,2]];tail=points[:,[1,2,0]]
 u=(seg[:,:,1]>p[1]+80)!=(tail[:,:,1]>p[1]+80)
 k=seg[u];v=tail[u]-k
 coords=(k+v*((p[1]+80-k[:,1])/v[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
 b=coords[:,0];e=coords[:,1]-b
 dist=np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
 return min(dist,default=999)
if __name__=='__main__':
 for a,z,var,f,p,r,h,to,yaw in routes(e):
    pt=np.array(to);print(f'{DISPLAY[a]:2}>{DISPLAY[z]:2}',np.round(floorhits(z,to)).astype(int), round(pt[1]),'wall',round(obs(z,pt)), 'yaw',yaw)
 for i in range(0xe0b040,0xe0b180,16):print(hex(i),np.frombuffer(e,'>f4',4,i).round(1))
