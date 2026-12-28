"""Skin the converted GU triangles in unscaled model units at actual clip frames."""
from preview import *
def matrices(bank,slot,frames):
 d=rr[8+bank][2]
 p,n,f,l=up('<4I',d,clips(d,'<')[slot])
 local=np.tile(np.array(m['local']).reshape(-1,4,4).transpose(0,2,1),(len(frames),1,1,1))
 goals={}
 for a in range(p,p+36*n,36):
  k,t=d[a+3],d[a+1]
  dt,x=unpack(d,a)
  v=sample(dt,x,frames,t==0)if len(dt)>1 else np.tile(x[0],(len(frames),1))
  if k==255:
   if t==4:world=v[:,:3]
   continue
  j=m['remap'][k]
  if t==0:local[:,j,:3,:3]=Rotation.from_quat(v).as_matrix()
  if t==1:local[:,j,:3,3]=v[:,:3]
  if t==2:goals[j]=v[:,:3]
 for j,x in goals.items():local[:,j,:3,:3]*=x[:,None,:]
 for j,item in enumerate(m['bone_list']):
  if item['parent']!=255:local[:,j]=local[:,item['parent']]@local[:,j]
 local[:,:,:3,3]+=world[:,None,:]
 return local@np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
def chunks():
 for x in m['mesh_list']:
  if x['drawMode']in(0,0x20,0xe4c0)or not x['visible'] or x['stride']!=28:continue
  if x['group'] in (3,4,8,9,13,14,100):continue
  start=x['vertexStart']
  p,idx,wt=arrays(m,x)
  pos=np.column_stack([p,np.ones(len(p))])
  s=x['streamOff']+start*28
  v=np.frombuffer(m['vb'],'u1',x['numVertices']*28,s).reshape(-1,28)
  uv=v[:,20:24].copy().view('<f2').astype('f')
  inds=np.array(list(model.strip_triangles(m['ib'],x['indexStart'],x['numIndices'])))-start
  yield int(x['material']==0),idx,pos,wt,uv,inds.reshape(-1)
mesh=list(chunks())
def parts(mat):
 for k,idx,pos,wt,uv,ix in mesh:
  xyz=np.einsum('nmij,nj,nm->ni',mat[idx],pos,wt)[:,:3]
  yield k,xyz,uv,ix
def low(bank,slot):
 d=rr[8+bank][2]
 f=up('<I',d,clips(d,'<')[slot]+8)[0]
 mat=matrices(bank,slot,np.arange(f))
 lower=np.full(f,1.e10)
 for k,idx,pos,wt,uv,ix in mesh:
  ids=np.unique(ix)
  for start in range(0,f,24):
   ymin=np.einsum('tnmj,nj,nm->tn',mat[start:start+24,idx[ids],1,:],pos[ids],wt[ids]).min(1)
   lower[start:start+24]=np.minimum(lower[start:start+24],ymin)
 return lower
if __name__=='__main__':
 for bank,j in [(0,46),(2,64),(2,74),(0,18),(0,20),(2,7),(3,26),(3,29)]:
  y=low(bank,j)
  print(bank,j,'min',int(y.min()),int(y.argmin()),'max',int(y.max()),int(y.argmax()))
  if j in (46,64,74):print(' '.join(str(i)+'='+str(round(y[i])) for i in range(32 if j==74 else 66,64 if j==74 else 118,2)))
