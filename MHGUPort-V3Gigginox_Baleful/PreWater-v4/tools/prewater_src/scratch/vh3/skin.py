from rig import *
def model(b):
 m=mod.parse(b)
 v=np.frombuffer(m['vb'],'u1',m['vertices']*28).reshape(-1,28)
 p=v[:,:6].copy().view('<i2')*m['invbind'][0][0]/32767+m['aabb'][:3]
 bones=np.array([k['index'] for k in m['bone_list']])[v[:,16:20]]
 w=np.c_[v[:,6:8].copy().view('<i2')/32767,v[:,24:].copy().view('<f2').astype(float)]
 w=np.c_[w,1-w.sum(1)]
 return m,v,p,bones,w
def show(b):
 m,v,p,bones,w=model(b)
 for x in m['mesh_list']:
  if x['group']!=0: continue
  off=x['vertexStart'];s=slice(off,off+x['numVertices'])
  if p[s,2].min()>-52:continue
  print(off,len(p[s]),np.round(p[s,2].min()),np.round(p[s,2].max()),Counter(bones[s][w[s]>.01].tolist()))
  for j in [0,1,13,*range(140,145)]:
   match=(bones[s]==j)&(w[s]>.03)
   if np.any(match):
    pos=p[s,2][match.any(1)]
    print(j,'range',pos.min().round(),pos.max().round(),'weight',w[s][match].mean().round(2))
if __name__=='__main__':
 for k in ['em085_02','em093_00','em085_13']:
  b=next(d for n,t,d in arc(v2.read(ROOT+NX+'arc/enemy/'+k+'.arc'))if t==MOD and n.startswith('enemy/')) if k.endswith('13')else bone.sk(k)[0]
  print(k);show(b)
