from verify import *
e=list(original_paths(ELF.read_bytes()))
back={(b,a):np.array(t) for a,b,_,_,_,t,_ in e}
for a,b,p,r,h,t,y in e:
 if (a,b) not in back:continue
 v=back[a,b].copy()
 if (a,b)==(10,8):v=np.array([-3250.,-15.,-2000.])
 d=(p-v);d[1]=0; d/=np.linalg.norm(d)
 line=[]
 for s in range(0,1001,100):
  k=v+d*s
  try:k[1]=floor(a,k)
  except:line.append('X');continue
  obs=obstacles(a,k)
  line.append('%s%d'%('!' if obs<75 else ' ',k[1]))
 print('%2d>%2d '%(DISPLAY[a],DISPLAY[b]),' '.join(line))
