from geom import *
import numpy as np
def read3(a):
 d=resource(stage(a),MOD)
 _,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
 names=[d[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
 for i in range(nm):
  m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
  v=np.frombuffer(d,'u1',m[1]*28,ov+m[5]+28*m[4]).reshape(-1,28)
  idx=np.frombuffer(d,'>u2',m[8],oi+m[7]*2)
  mat=m[2]>>8&4095
  p=v[:,:12].copy().view('>f4')
  yield names[mat],mat,m,p,v,idx
if __name__=='__main__':
 for a in [1,0]:
  print('area',a)
  for i,(n,k,m,p,v,idx) in enumerate(read3(a)):
   if i<2:print('vtx',v[0,:].tobytes().hex(),m)
   print(i,k,n,m[1],hex(m[3]),idx.min(),idx.max(),m[4],p.min(0).astype(int).tolist(),p.max(0).astype(int).tolist(),v[:,24:].mean(0).astype(int).tolist())
