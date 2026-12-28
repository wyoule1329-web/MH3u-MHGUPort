from fields import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
fig,ax=plt.subplots(1,2,figsize=(11,5))
for k,a in zip(ax,[0,1]):
 t,i,att=geom(a)
 k.add_collection(PolyCollection(t[:,:,[0,2]],array=t[:,:,1].mean(1),cmap='terrain',clim=(-700,300)))
 t,i,att=geom(a,True)
 for j,w in enumerate(att[:,0]):
  k.add_collection(PolyCollection(t[i==j][:,:,[0,2]],facecolors='none',edgecolors='C'+str(j),label=hex(w&65535),linewidth=1.3))
 for f,d,_,_,p,r,h,to,yaw in routes(ELF.read_bytes()):
  if f==a:k.add_patch(plt.Circle((p[0],p[2]),r,fill=False,edgecolor='white'))
  if d==a:k.text(to[0],to[2],str(f),color='black')
 k.set_xlim((-3200,2200) if not a else (-5500,4000));k.set_ylim((1800,-2850) if not a else (5200,-3800));k.legend(fontsize=7);k.grid(alpha=.36)
plt.tight_layout();plt.savefig('scratch/sp/p.png',dpi=90)
