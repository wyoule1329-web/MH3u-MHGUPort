from study import *
x=port(jhen[6][2],flip=True);y=dah[33][2]
def world(m):
 ls=[]
 for i,t in enumerate(m['bone_list']):
  p=t['parent'];r=np.array(m['local'][i]).reshape(4,4).T
  ls.append(ls[p]@r if p<i else r)
 return np.array(ls)
def verts(m,z):
 st=z['stride'];return np.frombuffer(m['vb'],'u1',count=st*z['numVertices'],offset=z['streamOff']+z['vertexStart']*st).reshape(-1,st)
