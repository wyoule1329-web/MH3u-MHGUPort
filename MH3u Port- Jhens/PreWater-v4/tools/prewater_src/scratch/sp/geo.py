from fields import *
b=ELF.read_bytes()
for a,d,v,f,p,r,h,to,yaw in routes(b):
 print(a,d,v,f,*map(int,p),int(r),int(h),'->',*map(int,to),round(floor(d,to)),hex(yaw))
for a in range(12):
 tri,ix,attr=geom(a,True)
 print(a,' '.join('%x=%d'%(k&65535,(ix==j).sum()) for j,k in enumerate(attr[:,0])))
for i in range(0xe0ac60,0xe0af40,48):print(hex(i),np.frombuffer(b,'>f4',12,i).round().astype(int).tolist())
