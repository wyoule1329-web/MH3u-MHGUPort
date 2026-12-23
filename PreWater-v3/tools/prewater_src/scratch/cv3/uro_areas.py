from inspectstage import *
import functools
base=zipfile.ZipFile('Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
@functools.lru_cache(None)
def mesh(a):return getground(8,a)
def surface(trg,x,y,z):
 tri,g,att=trg;v=tri[:,:,[0,2]];u=v[:,1:]-v[:,0:1];d=np.linalg.det(u);idx=np.where(abs(d)>1e-4)[0];a,b=np.einsum('ij,ijk->ik',[x,z]-v[idx,0],np.linalg.inv(u[idx])).T
 sel=idx[(a>=-1e-4)&(b>=-1e-4)&(a+b<=1.0001)]
 if not len(sel):return (None,None)
 j=sel[np.argmin(abs(tri[sel,:,1].mean(1)-y))]
 return int(att[g[j],1]&255),int(att[g[j],2]&65535)
if __name__=='__main__':
 print(len([n for n in base.namelist() if 'loc/arc/quest/q' in n]))
 hits=set()
 for name in base.namelist():
  if 'loc/arc/quest/q' not in name or not name.endswith('.arc'):continue
  for n,t,b in arc(base.read(name)):
   if 'z_m08d_' not in n or not b.startswith(b'esl'):continue
   for i in range(1,13):
    idx=struct.unpack_from('<I',b,4+4*i)[0]
    if not idx or idx>=len(b):continue
    for j in range(struct.unpack_from('<H',b,idx+8)[0]):
     row=struct.unpack_from('<H10B3fIHHI',b,idx+10+36*j)
     if row[0]!=0x1028:continue
     x,y,z=row[11:14]; rec=(i,round(x),round(y),round(z))
     if rec in hits:continue
     hits.add(rec);print(name[-12:],rec,surface(mesh(i),x,y,z)[0])
 print('Stock Uroktor locations',len(hits))
 for a,rs in tour.wildlife().items():
  for em,*_,x,y,z,yaw in rs:
   if em==0x1028:print('Coastal',DISPLAY[a],x,y,z,surface(geom(a),x,y,z)[1])
