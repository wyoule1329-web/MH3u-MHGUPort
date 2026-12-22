from show import *
from collections import Counter
ids=[470,474,478,480,481,483,484,485,487,489,493,494,495,496,541,542,543,544]
def check(m):
 keys=[k['index']for k in m['bone_list']]
 matches=Counter()
 for x in m['mesh_list']:
  if x['stride']!=28:continue
  v=np.frombuffer(m['vb'],'u1',x['numVertices']*28,x['streamOff']+28*x['vertexStart']).reshape(-1,28)
  g=np.array(keys)[v[:,16:20]]
  w=np.c_[v[:,6:8].copy().view('<i2')/32767,v[:,24:].copy().view('<f2').astype(float)]
  w=np.c_[w,1-w.sum(1)]
  matches[x['group']]+=np.count_nonzero((g==13)&(w>0.001))
 return str(dict(matches))
for q in ids:
 m=armor(q,'m','body')
 print(q,check(m),check(armor(q,'f','body')),[(j,b['index'],b['parent'])for j,b in enumerate(m['bone_list'])if b['index']in(0,13,14,17)])
