from donor4 import *
from collections import Counter
from test_tower import vertical
def getarea(i):return list(arc(read(f'loc/arc/stage/map_com/m{i}.arc')))
def info(i):return next(b for n,t,b in getarea(i) if 'a00' in n and b[:4]==b'SIS\0')
def floor(i):
 import sbc
 b=next(b for n,t,b in getarea(i) if 'a00' in n and n.endswith('g00'))
 s=sbc.parse(b)
 return np.frombuffer(s['verts'],'<f4').reshape(-1,4)[np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9],:3].astype(float)
def tri(x,idx):
 assert not np.any(idx==65535)
 a=np.lib.stride_tricks.sliding_window_view(idx-x['vertexStart'],3).copy()
 a[1::2]=a[1::2,::-1]
 return a[(a[:,0]!=a[:,1])&(a[:,0]!=a[:,2])&(a[:,1]!=a[:,2])]
if __name__=='__main__':
 for i in (34,30,32,38,39):
  d=info(i)
  print(i,[(struct.unpack_from('<3fHHff',d,j+4))for j in range(28,28+28*struct.unpack_from('<I',d,24)[0],28)][:3])
  states=Counter()
  for n,t,b in arc(read('arc/stage/m%02dd/a00.arc'%i)):
   if t==tower.MRL:
    for j in range(struct.unpack_from('<I',b,8)[0]):
     w=struct.unpack_from('<15I',b,struct.unpack_from('<I',b,24)[0]+60*j)
     states[hex(w[3])]+=1
  print(states)
 f=floor(30)
 for x,z in ((-567,600),(-250,-370),(-1000,75),(-900,600),(-1600,260),(-300,0)):print(x,z,vertical(f,x,z))
 for n,j,x,name,path,p,v,idx in donor(30):
  if j not in (10,11,12,13,14) or not n.endswith('m24a00d'):continue
  a=tri(x,idx)
  print(j,len(a),np.percentile(p[:,1],[0,5,50,95,100]).astype(int))
  if j==13:
   print('outliers', np.percentile(p,[0,10,50,75,95,100],axis=0).astype(int))
