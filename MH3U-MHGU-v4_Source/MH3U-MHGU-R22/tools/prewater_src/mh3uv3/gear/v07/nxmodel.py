from struct import unpack_from as up, pack as pk
from ref import tools_mod as tm
import numpy as np
from ref import model
def conv(d,flip=False):
 assert d[:6]==b'\0DOM\0\xe6'
 _,nb,nm,nmat,nv,ni,ne,vb,nt,ng,ns,ob,og,omat,om,ov,oi=up('>4H13I',d,4)
 q=bytearray(d[:oi])
 def swap(i,j,s=4):
  q[i:j]=np.frombuffer(d[i:j],np.uint8).reshape(-1,s)[:,::-1].tobytes()
 swap(0,4);swap(4,12,2);swap(12,124)
 for p in range(ob,ob+24*nb,24):swap(p+4,p+24)
 swap(ob+24*nb,ob+152*nb)
 for p in range(og-28*ns,og,28):swap(p,p+4)
 swap(og,omat);swap(om+48*nm,om+48*nm+4)
 ib=bytearray()
 for p in range(om,om+48*nm,48):
  dm,n,c,h,s,o,t,i,r,x,y,sk,j,*_=up('>HH8IBBHHHI',d,p)
  st=h>>8&255
  assert h>>2&63==3 and r%3==0 and x==0
  a=np.frombuffer(d,'>u2',r,oi+2*i)
  assert a.min()>=s and a.max()<s+n,(n,s,a.min(),a.max())
  idx=np.full((r//3,4),65535,'<u2');idx[:,:3]=a.reshape(-1,3)
  h2=(h>>31)|((h>>30&1)<<1)|((h>>29&1)<<2)|((h>>24&31)<<3)|((h>>16&255)<<8)|(st<<16)|(4<<24)|((h>>1&1)<<30)
  c2=(c>>20)|((c>>8&4095)<<12)|((c&255)<<24)
  q[p:p+48]=pk('<HH8IBBHHHI',0xeeda if dm==0xe4c0 else dm,n,c2,h2,s,o,t,len(ib)//2,len(idx)*4-1,0,y,sk,j,0,0,0)
  ib.extend(idx.tobytes()[:-2])
  b=ov+s*st+o
  z=np.frombuffer(q,np.uint8,n*st,b).reshape(n,st)
  for j in [0,4,8,16,20]+([36,40] if t==0x866b6018 else []):
   z[:,j:j+4]=z[:,j:j+4][:,::-1].copy()
  if not flip:z[:,20:24]=(1-z[:,20:24].copy().view('<f4')).view('u1')
 q[16:20]=pk('<I',len(ib)//2)
 return bytes(q+ib)
def port(d,gear=False,flip=False):
 q=conv(d,flip)
 o=model.convert(q,edges=gear,vcolour=True)
 m=tm.parse(q);n=tm.parse(o)
 for k in ['local','invbind','remap','bone_list']:assert m[k]==n[k]
 return o
def armor(g,i,part):return f'arc/player/mod/{g}/pl{i:03}/{g}_{part}{i:03}.arc'
def wp(n,i):return f'arc/weapon/mod/w{n:02}/w{n:02}_{i:02}.arc'
