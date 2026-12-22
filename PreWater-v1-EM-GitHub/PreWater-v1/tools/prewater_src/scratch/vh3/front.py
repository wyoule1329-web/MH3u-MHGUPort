from look import *
from mod4u2gu import strip_triangles
def stats(m):
 for x in m['mesh_list']:
  if x['stride']!=28 or x['group']!=0:continue
  v=np.frombuffer(m['vb'],'u1',x['numVertices']*28,x['streamOff']+x['vertexStart']*28).reshape(-1,28)
  tri=np.array(strip_triangles(m['ib'],x['indexStart'],x['numIndices']))-x['vertexStart']
  p=v[:,:6].copy().view('<i2').astype(float)/32767*m['invbind'][0][0]+m['aabb'][:3]
  a,b,c=p[tri].transpose(1,0,2)
  normal=np.cross(b-a,c-a)
  vnorm=v[:,8:11].view('i1').astype(float)/127
  score=np.sum(normal*vnorm[tri].mean(1),axis=1)
  uv=v[:,20:24].copy().view('<f2')
  yield (len(v),round((score>0).mean(),2),round((score<0).mean(),2),round(float(uv.min()),2),round(float(uv.max()),2))
if __name__=='__main__':
 for q in [533,541,543,544]:
  for p in ['helm','body','wst','leg','arm']:
   a=v2get(q,'m',p) if q!=533 else list(arc((gu/'arc/player/com/m/533'/f'{p}.arc').read_bytes()))
   m=mod.parse(next(b for n,t,b in a if t==MOD))
   print(q,p,' '.join('/'.join(map(str,t)) for t in stats(m)))
