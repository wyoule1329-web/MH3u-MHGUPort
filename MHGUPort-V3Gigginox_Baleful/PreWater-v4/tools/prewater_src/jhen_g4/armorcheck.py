"""Check each exported skin against the source weights in the GU joint space."""
from outfit import *
from scipy.spatial.transform import Rotation
def arrays(m,z):
 st=z['stride'];p=z['streamOff']+z['vertexStart']*st
 v=np.frombuffer(m['vb'],'u1',z['numVertices']*st,offset=p).reshape(-1,st)
 pos=v[:,:6].copy().view('<i2')/32767
 if st==20:
  assert np.all(v[:,12:16].sum(1)==255)
  return pos,v[:,8:12],v[:,12:16]/255
 assert st==28
 a=np.column_stack([v[:,6:8].copy().view('<i2')/32767,v[:,24:28].copy().view('<f2')])
 return pos,v[:,16:20],np.column_stack([a,1-a.sum(1)])
def pose(ref,kind):
 # Use the host player's joint translations, with artificial joint rotations.
 W=regear.transforms(ref)
 refpos={r['index']:W[i,:3,3] for i,r in enumerate(ref['bone_list'])}
 rot={0:np.eye(4)}
 rot[0][:3,3]=[0,105,0]
 if kind==0:return {k:rot[0]for k in refpos}
 for k,a in [(1,0),(2,0),(3,2),(4,3),(5,2),(6,5),(7,6),(8,7),(9,2),(10,9),(11,10),(12,11),(14,0),(15,14),(16,15),(17,0),(18,17),(19,18)]:
  if k not in refpos:continue
  angles={6:(0,0,-64),10:(0,0,64),4:(0,22,0),14:(-38,0,0),15:(60,0,0),17:(12,0,0),18:(15,0,0)}
  if kind==2:angles.update({14:(-66,0,-6),15:(95,0,0),17:(-66,0,6),18:(95,0,0),1:(18,0,0),4:(-12,-18,0)})
  mat=np.eye(4);mat[:3,:3]=Rotation.from_euler('xyz',angles.get(k,(0,0,0)),degrees=True).as_matrix()
  mat[:3,3]=refpos[k]-mat[:3,:3]@refpos[k]
  rot[k]=rot.get(a,rot[0])@mat
 return rot
def bend(m,mat,p,bi,wt,source=False):
 W=regear.transforms(m)
 ib=np.array(m['invbind']).reshape(-1,4,4).transpose(0,2,1)
 names=[b['index']for b in m['bone_list']]
 if source:names=[0 if i==13 else 4 if i>=20 else i for i in names]
 skin=np.array([mat[i]for i in names])@W@ib
 return np.einsum('nmij,nj,nm->ni',skin[bi],np.column_stack([p,np.ones(len(p))]),wt)[:,:3]
def validate():
 total=0;edges=0;worst=0
 for g in 'mf':
  for n in [559,560,561,562]:
   for part in ['body','helm','leg','arm','wst']:
    path=f'arc/player/com/{g}/{n}/{part}.arc'
    rows=read((ROOT/path).read_bytes())[1]
    stock=read(v(path.replace(str(n),str(342+(n-559)%2))))[1]
    assert not any(t==regear.CTC for k,t,d in rows)
    if part=='helm':
     a,=[d for k,t,d in rows if t==regear.XFS]
     b,=[d for k,t,d in stock if t==regear.XFS]
     for i in range(32):
      p=475+i*20
      assert a[p:p+2]==b'\xff\xff' and a[p-6:p]==b[p-6:p]
    m,=[tm.parse(d) for k,t,d in rows if t==M]
    template,=[tm.parse(d) for k,t,d in stock if t==M]
    buf,=[conv(d,True) for k,t,d in w.cafe(armor(g,n-449 if n<=560 else n-416,part)) if t==M]
    source=tm.parse(buf)
    assert [x['index']for x in m['bone_list']]==[x['index']for x in template['bone_list'] if x['index']<20]
    assert m['remap'][13]==255
    if part in ['body','leg','wst']:assert m['remap'][0]==0
    for z in m['mesh_list']:
     p,bx,wt=arrays(m,z)
     assert bx.max()<m['bones'] and np.isfinite(wt).all()
     if z['stride']==20:
      edges+=len(p); continue
     total+=len(p)
     a,=[a for a in source['mesh_list'] if a['vertexStart']==z['vertexStart']]
     p0,_,_,i0,w0,_=model.read_4u_vertices(buf,source,a)
     for j in range(3):
      mat=pose(template,j)
      end=bend(m,mat,p,bx,wt)
      start=bend(source,mat,p0,i0,w0,True)
      err=np.linalg.norm(end-start,axis=1).max()
      worst=max(worst,err)
      assert err<.12,(path,j,err)
 print('PASS 40 armor models in neutral, stride and crouch test poses,',total,'surface vertices and',edges,'edge vertices. Max error',round(worst,4),'model units.')
 print('PASS hips use GU joint 0. No stray cloth dependencies. Eight helms have face visibility on for all 32 hairstyles and retain hair masks.')
if __name__=='__main__':validate()
