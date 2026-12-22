import numpy as np
from fields import *
import scene
from scipy.spatial import cKDTree
from collections import Counter
def mesh(a):
 rs=list(scene.cafe_meshes(a));ps=[];ts=[];ls=[];part=[]
 count=0
 for i,(sky,nm,path,bl,p,n,uv,c,idx) in enumerate(rs):
  if sky or bl or '_SP' in nm:continue
  f=idx.reshape(-1,3);ps.extend(p);ts.extend(f+count);ls.extend([i]*len(f));count+=len(p);part.extend([i]*len(p))
 ps=np.array(ps);ts=np.array(ts)
 # open geometric boundaries, excluded steep walls
 vs,j=np.unique(ps,axis=0,return_inverse=True)
 j=j.ravel();f=j[ts]
 e=np.vstack([f[:,[i,(i+1)%3]] for i in range(3)]);e.sort(axis=1)
 lines,idx,h=np.unique(e,axis=0,return_index=True,return_counts=True)
 faces=idx%len(f)
 v=vs[lines].mean(1)
 pts=ps[ts]
 normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
 normals/=np.maximum(np.linalg.norm(normals,axis=1),.00001)[:,None]
 near=np.linalg.norm(v[:,::2],axis=1)<8200
 keep=(h==1)&(np.abs(normals[faces,1])>.58)&near
 ids=np.flatnonzero(keep);good=[]
 for i in ids:
  p=v[i]
  try:y=floor(a,p)
  except ValueError:continue
  if abs(p[1]-y)<60:good.append(i)
 subset=lines[good];vix=np.unique(subset)
 if not len(vix):print('area',a,'none');return
 pairs=cKDTree(vs[vix]).query_pairs(4.)
 dists=[np.linalg.norm(vs[vix[x]]-vs[vix[y]]) for x,y in pairs]
 print('area',a,'boundaries',len(ids),'near floor',len(good),'pairs',len(pairs),'under .1',sum(d<.1 for d in dists),'owners',Counter(rs[ls[faces[k]]][2].split('/')[-1][-13:] for k in good).most_common(4),flush=True)
for a in range(12):mesh(a)
