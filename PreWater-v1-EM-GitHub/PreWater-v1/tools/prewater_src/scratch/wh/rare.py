from mapgear import *
x=np.frombuffer(b,'u1')
for step in range(12,81,2):
 n=np.arange(0xde4360,len(b)-step*362)
 n=n[(x[n+219*step]>=6)&(x[n+219*step]<=9)&(x[n+220*step]==x[n+219*step])]
 for l in [5,30,50,70,90,100,110,160,250,288,305,313,330,345]:
  y=x[n+l*step];n=n[(y<=10)&(y>=1)&((l>95) | (y<=5))&((l<250)|(y>=6))]
 if len(n):print(step,len(n),[hex(i)for i in n[:6]],x[n[0]:n[0]+350*step:step*15].tolist())
