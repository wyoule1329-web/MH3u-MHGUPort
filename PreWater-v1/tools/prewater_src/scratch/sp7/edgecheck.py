from fields import *
from scipy.spatial import cKDTree
import scene,collections,sys
def assess(a):
 rows=list(scene.cafe_meshes(a))
 pairs={};seen=set()
 for j,(sky,nm,path,bl,p,n,uv,c,idx) in enumerate(rows):
  if sky or bl or '_SP' in nm: continue
  for tri in p[idx.reshape(-1,3)]:
   label=tuple(sorted(pt.tobytes() for pt in tri))
   if label in seen:continue
   seen.add(label)
   for u,v in [(0,1),(1,2),(2,0)]:
    key=tuple(sorted((label[u],label[v])))
    pairs[key]=None if key in pairs else (j,np.array([np.frombuffer(k,'<f4') for k in key]))
 lines=[(j,p) for x in pairs.values() if x is not None for j,p in [x] if np.linalg.norm(p.mean(0)[::2])<9800 and p[:,1].max()<200 and p[:,1].min()>-800]
 v=np.unique(np.vstack([p for j,p in lines]),axis=0)
 tree=cKDTree(v)
 cnt=collections.Counter()
 for j,(p,q) in lines:
  r=q-p;length=np.linalg.norm(r)
  if length<30:continue
  pts=v[tree.query_ball_point((p+q)/2,length/2+4.)]
  k=(pts-p)@r/length
  dist=np.linalg.norm(pts-p-k[:,None]*r/length,axis=1)
  for i in np.flatnonzero((k>4)&(k<length-4)&(dist<8)):
   cnt[round(float(dist[i]),1)]+=1
 print('area',DISPLAY[a],len(lines),len(v),cnt.most_common(12),sum(cnt.values()))
for a in range(12):assess(a)
