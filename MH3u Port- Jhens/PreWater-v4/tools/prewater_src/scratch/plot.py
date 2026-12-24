from arena import *
import matplotlib
matplotlib.use('agg')
from matplotlib import pyplot as p
from matplotlib.collections import PolyCollection
fig,axs=p.subplots(2,1,figsize=(9,9))
for a,ax in zip([1,0],axs):
 v,t=col3(a,'g')
 tri=v[t[:,:3]]
 ax.add_collection(PolyCollection(tri[:,:,[0,2]],array=np.clip(tri[:,:,1].mean(1),-80,180),edgecolors='#33333355',linewidth=0.25))
 v,t=col3(a,'w')
 for tt in t:
  w=v[tt[:3]]
  if w[:,1].max()>0:ax.plot(w[:,0],w[:,2],['red','lime','white','blue','cyan','yellow'][tt[3]])
 ax.set_aspect('equal');ax.set_xlim(1000,19000);ax.set_ylim(14400,4700)
p.tight_layout();p.savefig('scratch/plan.png')
