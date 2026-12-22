from check4 import *
def materials(b):
 n,nt,_,o,mo=struct.unpack_from('<5I',b,8)
 for j in range(n):
  w=struct.unpack_from('<15I',b,mo+60*j)
  paths=[]
  for k in range(w[13],w[13]+w[2],12):
   r,id,y=struct.unpack_from('<3I',b,k)
   if r==id==y==0:break
   if r&15==3 and id and id<=nt:
    path=b[o+76*(id-1)+12:][:64].split(b'\0')[0].decode().replace('\\','/')
    paths.append(path)
  yield w[1],paths
def donor(i):
 a=list(arc(read('arc/stage/m%02dd/a00.arc'%i)))
 for n,t,b in a:
  if t!=tower.MOD:continue
  m=mod.parse(b)
  refs=dict(materials(next(d for k,r,d in a if k==n and r==tower.MRL)))
  for j,x in enumerate(m['mesh_list']):
   name=m['material_names'][x['material']]
   paths=refs.get(tower.namehash(name),[])
   path=paths[0] if paths else ''
   w=x['stride']
   v=np.frombuffer(m['vb'],'u1',x['numVertices']*w,x['streamOff']+w*x['vertexStart']).reshape(-1,w)
   p=v[:,:12].copy().view('<f4')
   idx=np.frombuffer(m['ib'],'<u2',x['numIndices'],x['indexStart']*2).astype(int)
   yield n,j,x,name,path,p,v,idx
if __name__=='__main__':
 for i in (34,30,32,38):
  print(i)
  for n,j,x,name,path,p,v,idx in donor(i):
   if 'canp' not in path and 'camp' not in path and 'item_box' not in path and 'tenmaku' not in path:continue
   print(n.split('/')[-1],j,path.split('_')[-2],len(p),hex(x['fmt']),x['alpha'],x['group'],x['vertexStart'],p.min(0).astype(int),p.max(0).astype(int))
