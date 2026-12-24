from feet import *
import inspect
@lru_cache(None)
def donor():
 d,db,di,box,dp=cr.bone.sk('em055_00')
 b=body(stock(55));z=equip.mod.parse(b);src=[]
 for x in z['mesh_list']:
  if x['stride']!=40 or x['group']!=0:continue
  a=np.frombuffer(b,'u1',x['numVertices']*40,z['offsets']['vb']+x['streamOff']+x['vertexStart']*40).reshape(-1,40)
  src.append(a)
 a=np.concatenate(src);p=a[:,:6].copy().view('<i2')/32767*di[0,0]+box[:3]
 uv=a[:,20:24].copy().view('<f2').astype(float)
 norm=a[:,8:12].copy().view('i1');tan=a[:,12:16].copy().view('i1')
 return p,uv,norm,tan
moves={}
def remap(p,gb,w,n,tan,uv,tags,shadow):
 foot=np.isin(np.array(tags)[gb],[17,21])
 sel=(foot*w).sum(1)>0
 if not sel.any():return
 pp,tex,nor,tt=donor()
 for k in np.where(sel)[0]:
  pos=p[k];coord=tuple(pos.round(2))
  factor=w[k]@foot[k]
  y,z=pos[1:]
  estimate=pos+factor*np.array([0.,z-356-y,-y-564-z])
  if shadow:
   if coord in moves:p[k]=moves[coord]
   else:
    if verbose:print('shadow',pos.round(),estimate.round())
    p[k]=estimate
   continue
  diff=np.linalg.norm(tex-[uv[k,0],1-uv[k,1]],axis=1)
  options=np.where((diff<.002)&(np.abs(pp[:,0]-pos[0])<1))[0]
  assert options.size,(pos,uv[k])
  i=options[np.argmin(np.linalg.norm(pp[options]-estimate,axis=1))]
  if verbose and np.linalg.norm(pp[i]-estimate)>12: print('far',pos.round(),factor.round(2),estimate.round(),pp[i].round())
  if coord in moves:assert np.linalg.norm(moves[coord]-pp[i])<.3
  moves[coord]=pp[i]
  p[k]=pp[i];n[k]=nor[i];tan[k]=tt[i]
def buildfoot():
 # Capture exact correspondences for the lower detail shadow first.
 global verbose
 verbose=False
 code=inspect.getsource(rig9.mesh9).replace('def mesh9','def fixed').replace('   norm=(p-dbox','   if not tail:remap(p,gb,w,n,tan,uv,tags,shadow)\n   norm=(p-dbox')
 exec(code,globals())
 fixed(73,55)
 verbose=False
 return fixed(73,55)
if __name__=='__main__':
 b=buildfoot()
 print(len(moves));show(b)
