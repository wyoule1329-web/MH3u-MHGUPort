from scene import *
from collections import Counter
stats=Counter();states=Counter()
for a in range(12):
 rows=stage(a);print('ROOM',a,'label',DISPLAY[a])
 for n,t,d in rows:
  if t!=MOD or not n.startswith('stage') or (n.split('/')[-1]==f'm02a{a:02}d' or 'suimen' in n):continue
  mr=[b for k,t,b in rows if k==n and t==MRL]
  tx=[]
  if mr:
   mrl=mr[0]
   _,_,nm,nt,_,to,mo=struct.unpack_from('>4s6I',mrl)
   paths=[mrl[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(to,mo,76)]
   for i in range(nm):
    w=struct.unpack_from('>15I',mrl,mo+60*i)
    x,y,k=struct.unpack_from('>III',mrl,w[13]+24)
    states[(hex(w[3]),x>>28)]+=1
    if x>>28==3 and 0<y<=nt:tx.append(paths[y-1].split('-')[-1].split('_BM')[0])
  magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
  fmt=[]
  for i in range(nm):
   m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
   fmt.append(hex(m[6]))
   stats[(nb,(m[3]>>8)&255,fmt[-1])]+=m[1]
  p=np.frombuffer(d,'>f4',12,64).round().astype(int)
  print(n.split('/')[-1].replace(f'm02a{a:02}d',''),nb,nv,','.join(map(str,p[:4])),','.join(set(fmt)),','.join(dict.fromkeys(tx))[:75])
print(stats,states)
