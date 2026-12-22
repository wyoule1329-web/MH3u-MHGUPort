from inspectstage import *
from scipy.spatial import cKDTree
for a in [7,9,4,8]:
 tri,g,att=geom(a)
 ts=[];nm=[]
 for sky,name,path,bl,p,n,uv,c,ix in scene.cafe_meshes(a,True):
  k=path.split('/')[-1].replace(f'm05a{a:02}d-t-','').removesuffix('_BM')
  if bl and (c[:,3].max()<170 or c[:,3].mean()<110):continue
  t=p[ix.reshape(-1,3)]
  ts.extend(t.mean(1));nm.extend([k]*len(t))
 dist,ind=cKDTree(ts).query(tri.mean(axis=1))
 print('area',DISPLAY[a])
 for surface in sorted(set(att[g,2])):
  wh=(att[g,2]==surface)&(dist<60)
  print(surface,wh.sum(),Counter(np.array(nm)[ind[wh]].tolist()).most_common(5))
