from feet import *
def samples(b):
 d,db,di,box,dp=cr.bone.sk('em055_00')
 z=equip.mod.parse(b);ps=[];tags=[];uvs=[]
 for x in z['mesh_list']:
  if x['stride']not in [28,36,40] or x['drawMode']==0xe4c0:continue
  a=np.frombuffer(b,'u1',x['numVertices']*x['stride'],z['offsets']['vb']+x['streamOff']+x['vertexStart']*x['stride']).reshape(x['numVertices'],-1)
  p=a[:,:6].copy().view('<i2')/32767*di[0,0]+box[:3]
  ps.append(p); tags.append(db[a[:,16],0]);uvs.append(a[:,20:24].copy().view('<f2').astype(float))
 return np.concatenate(ps),np.concatenate(tags),np.concatenate(uvs)
if __name__=='__main__':
 p,i,u=samples(body(stock(55)));q,j,v=samples(body(list(arc(latest(actorfile(55))))))
 for t in [15,16,17,20,21,40,50]:
  pairs=[]
  for k in np.where(j==t)[0]:
   l=np.where((np.linalg.norm(v[k]-u,axis=1)<0.001)&(i==t))[0]
   if len(l):pairs.append((q[k],p[l[0]]))
  print(t,len(pairs))
  if len(pairs):
   a,b=np.stack(pairs).transpose(1,0,2);L,_,R=np.linalg.svd((a-a.mean(0)).T@(b-b.mean(0)));rot=L@R;delta=b.mean(0)-a.mean(0)@rot
   print(rot.round(3),delta.round(2),np.quantile(np.linalg.norm(a@rot+delta-b,axis=1),[.1,.5,.9]))
   if t==17:print(np.stack(pairs)[::10].round(1))
def match():
 p,i,u=samples(body(stock(55)));q,j,v=samples(body(list(arc(latest(actorfile(55))))))
 for t in [15,16,17,20,21]:
  rows=[]
  for k in np.where(j==t)[0]:
   r=q[k].copy()
   if t in [17,21]:r[1],r[2]=r[2]-356,-r[1]-564
   l=np.where((np.linalg.norm(v[k]-u,axis=1)<0.002)&(np.abs(p[:,0]-q[k,0])<1))[0]
   if len(l):rows.append([*q[k],*p[l[np.argmin(np.linalg.norm(p[l]-r,axis=1))]]])
  print(t,len(rows),sum(j==t))
  a=np.array(rows)
  if len(a):print(a[::max(1,len(a)//6)].round().astype(int))
