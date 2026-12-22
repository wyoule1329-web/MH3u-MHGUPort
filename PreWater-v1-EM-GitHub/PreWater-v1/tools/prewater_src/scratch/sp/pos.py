from look import *
from tower import *
fm=collections.Counter();miss=collections.Counter();mt=collections.Counter()
for a in [0,1]:
 rows=st(2,a)
 for n,t,d in rows:
  if t!=MOD or not n.startswith('stage') or (n.split('/')[-1]!=f'm02a{a:02}d' and 'suimen' not in n):continue
  mrl=next(b for k,t,b in rows if k==n and t==MRL)
  _,_,nm,nt,_,to,mo=struct.unpack_from('>4s6I',mrl)
  paths=[mrl[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(to,mo,76)]
  r={}
  for i in range(nm):
   w=struct.unpack_from('>15I',mrl,mo+60*i)
   x,y,k=struct.unpack_from('>III',mrl,w[13]+24)
   path=paths[y-1] if x>>28==3 and 0<y<=nt else 'NONE'
   r[w[1]]=path,hex(w[3])
  magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
  names=[d[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
  for i in range(nm):
   m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
   mat=m[2]>>8&4095;name=names[mat]
   path,state=r.get(namehash(name),('BAD','none'))
   if not any(y==path for y,t,b in rows):miss[path]+=m[1]
   fm[hex(m[6]),(m[3]>>8)&255]+=m[1];mt[state,name[:5]]+=m[1]
   if a==0 and mat<45 or a==1 and mat not in (24,28,36):continue
   if m[6]!=0x59dc400b:continue
   v=np.frombuffer(d,'u1',m[1]*28,ov+m[5]+28*m[4]).reshape(-1,28)
   pos=v[:,:12].copy().view('>f4').reshape(-1,3)
   if a==0 and np.max(abs(pos))>3300:continue
   print(mat,path.split('-')[-1],pos.min(0).round().astype(int),pos.max(0).round().astype(int))
