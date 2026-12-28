from check4 import *
def meshes(g):
 for i,x in enumerate(g['mesh_list']):
  w=x['stride']
  if w<28:continue
  start=x['vertexStart']
  v=np.frombuffer(g['vb'],'u1',x['numVertices']*w,x['streamOff']+w*start).reshape(-1,w)
  p=v[:,:6].copy().view('<i2') if w!=28 else v[:,:12].copy().view('<f4')
  o=16 if w==32 else 20
  uv=v[:,o:o+4].copy().view('<f2').astype(float)
  idx=np.frombuffer(g['ib'],'<u2',x['numIndices'],x['indexStart']*2).astype(int)
  yield i,x,v,p,uv,idx
if __name__=='__main__':
 for n,t,b in arc(read(em)):
  if t==tower.MOD and n.startswith('enemy'):
   g=mod.parse(b)
   print(g['aabb'])
   for i,x,v,p,uv,idx in meshes(g):
    print(i,x['group'],p.min(0).astype(int),p.max(0).astype(int),np.round(uv.min(0),3),np.round(uv.max(0),3),x['vertexStart'],idx.min(),idx[idx!=65535].max())
