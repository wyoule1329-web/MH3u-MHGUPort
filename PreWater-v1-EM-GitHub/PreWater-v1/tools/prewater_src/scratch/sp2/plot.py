from fields import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
import sys
def plot(a,k,edges):
 t,i,att=geom(a)
 k.add_collection(PolyCollection(t[:,:,[0,2]],array=t[:,:,1].mean(1),cmap='terrain',clim=(-700,700)))
 t,i,att=geom(a,True)
 for j,w in enumerate(att[:,0]):
  k.add_collection(PolyCollection(t[i==j][:,:,[0,2]],facecolors='none',edgecolors='black' if w&65535!=63 else '#888888',linewidth=.65,alpha=.76))
 pos=[]
 for f,d,p,r,h,to,yaw in edges:
  if f==a:k.add_patch(plt.Circle((p[0],p[2]),r,fill=False,edgecolor='red',lw=1.8))
  if d==a:
   k.scatter(to[0],to[2],s=40,color='white',edgecolors='black')
   k.text(to[0]+50,to[2]+60,str(DISPLAY[f]),color='navy',size=13)
   pos.append(to[::2])
 if not a:pos=[(-1900,-1100),(0,0)]
 (x,y),(X,Y)=np.min(pos,0)-2350,np.max(pos,0)+2350
 k.set_xlim(x,X);k.set_ylim(Y,y);k.set_aspect('equal');k.grid(alpha=.36);k.set_title(str(DISPLAY[a]))
if __name__=='__main__':
 w=len(sys.argv)-1;fig,ax=plt.subplots(1,w,figsize=(4*w,5),squeeze=False)
 for k,s in zip(ax[0],sys.argv[1:]):plot(DISPLAY.index(int(s)),k,list(paths(ELF.read_bytes())))
 plt.tight_layout();plt.savefig('scratch/sp2/test.png',dpi=90)
