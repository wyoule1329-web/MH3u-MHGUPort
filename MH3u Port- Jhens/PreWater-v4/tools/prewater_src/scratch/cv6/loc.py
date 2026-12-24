from inspect6 import *
def guinfo(s,a):
 for n,t,b in arc(Path(f'scratch/gu/nativeNX/loc/arc/stage/map_com/{s}.arc').read_bytes()):
  if not n.endswith(f'a{a:02}d-a-g00'):continue
  c=sbc.parse(b)
  attr=np.frombuffer(c['groups'],'<u4').reshape(-1,8)
  i=np.frombuffer(c['tris'],'<u2').reshape(-1,16)[:,6:10]
  vs=np.frombuffer(c['verts'],'<f4').reshape(-1,4)[:,:3]
  for j,k in enumerate(attr):
   v=vs[i[i[:,3]==j,:3]].reshape(-1,3)
   if len(v):yield j,k,v
if __name__=='__main__':
 for j,k,v in guinfo("m05",3):
  print(j,*(hex(x) for x in k[:6]),len(v),ranges(v))
 for s in ('m05','m08'):
  for a in range(13):
   for j,k,v in guinfo(s,a):
    if k[2] in (2,4):print(s,a,j,[hex(x)for x in k[:4]],len(v),ranges(v))
