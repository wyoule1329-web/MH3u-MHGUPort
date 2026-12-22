from inspect6 import *
def study(g,h=''):
 g1=g
 for i,(t,ids,attr) in enumerate(g1):
  for j,a in enumerate(attr):
   v=t[ids==j]
   if not v.size:continue
   if h=='a' and not ((v[:,:,0].max()>7650 and v[:,:,2].min()<2850)):continue
   pts=v.reshape(-1,3)
   print(h,'gw'[i],j,*(hex(k) for k in a[:4]),len(v),ranges(pts))
   if h=='a' and i==1 and j in [3,7,6]:
    print(' ',np.unique(pts.round(0).astype(int),axis=0).tolist()[:18])
def get(s,a):
 result={}
 for n,t,b in arc(Path(f'scratch/gu/nativeNX/loc/arc/stage/map_com/{s}.arc').read_bytes()):
  if not any(n.endswith(f'a{a:02}d-a-{kind}00')for kind in 'gw'):continue
  c=sbc.parse(b)
  attr=np.frombuffer(c['groups'],'<u4').reshape(-1,8)
  i=np.frombuffer(c['tris'],'<u2').reshape(-1,16)[:,6:10]
  vs=np.frombuffer(c['verts'],'<f4').reshape(-1,4)[:,:3]
  assert len(c['parts'])==1
  result[n[-3]]=(vs[i[:,:3]],i[:,3],attr)
 return result['g'],result['w']
if __name__=='__main__':
 study([geom(3),geom(3,True)],'a')
 for s,a in [('m05',3),('m05',1),('m08',1),('m05',4),('m08',0)]:study(get(s,a),s+str(a))
