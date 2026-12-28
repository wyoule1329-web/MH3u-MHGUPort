from floorcheck import *
from vapour import stages
mother=tex.decode(rr[3][2]).copy();mother[:,:,3]=255
night=tex.decode(rr[1][2]).copy();night[:,:,3]=255
nodules=tex.decode(rr[0][2]).copy();nodules[:,:,3]=255
atlas=tex.decode(rr[371][2]).copy()
def asset(id):
 q=tm.parse(rr[373][2]);z=next(x for x in q['mesh_list']if x['group']==id)
 st=z['vertexStart'];v=np.frombuffer(q['vb'],'u1',z['numVertices']*24,st*24).reshape(-1,24)
 xyz=v[:,:12].copy().view('<f4');uv=v[:,16:20].copy().view('<f2')
 idx=np.array(list(model.strip_triangles(q['ib'],z['indexStart'],z['numIndices'])))-st
 return np.column_stack((xyz,uv))[idx.reshape(-1)].astype('f')
def posed(b,s,frame,rage=False):
 d=matrices(b,s,[frame])[0];z=[[],[]]
 for k,p,u,ix in parts(d):z[k].append(np.column_stack([p,u])[ix])
 return [(np.concatenate(g).astype('f'),t)for g,t in zip(z,(night if rage else mother,nodules))]
if __name__=='__main__':
 for i in range(4):
  p=asset(i);print(i,len(p),p.min(0).round(1),p.max(0).round(1))
  draw('prop%d'%i,[(p,atlas)],(35,10,0),230,152)
 for i,(b,s,f,r) in enumerate([(0,1,35,False),(0,1,35,True),(1,1,30,False),(1,1,60,False),(2,12,73,False),(2,3,140,False)]):
  shapes=posed(b,s,f,r);p=shapes[0][0];print(s,f,p[:,:3].min(0).round(1),p[:,:3].max(0).round(1))
  draw('mod%d'%i,shapes,(52,9,0),360,206)
