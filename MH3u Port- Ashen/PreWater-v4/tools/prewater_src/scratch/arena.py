from probe import *
def col3(a,k):
 d=next(b for n,t,b in arc3(pull('arc/stage/m25/m25.arc')) if nm(n)==f'm13a0{a}d-a-{k}00')
 _,ng,na,nb,nc=struct.unpack_from('>HHIII',d,16)
 o=d.find(b'CHVB')+176
 v=np.frombuffer(d,'>f4',nc*4,o+32*nb).reshape(-1,4)[:,:3]
 tri=np.frombuffer(d,'>u2',nb*16,o).reshape(-1,16)[:,6:10]
 return v,tri
def colg(a,k):
 d=next(b for n,t,b in port.arc(get('loc/arc/stage/map_com/m34.arc')) if nm(n)==f'm18a0{a}d-a-{k}00')
 s=sbc.parse(d)
 return np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3],np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:10]
if __name__=='__main__':
 for f in col3,colg:
  for a in (0,1):
   for k in 'wg':
    v,tri=f(a,k)
    for g in set(tri[:,3]):
     p=v[tri[tri[:,3]==g,:3].ravel()]
     print(f.__name__,a,k,g,len(p)//3,p.min(0).astype(int),p.max(0).astype(int))
