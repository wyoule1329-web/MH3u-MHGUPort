from catalogue import *
b=ELF.read_bytes(); names=threeitems()
for shift in range(4):
 x=np.frombuffer(b,'u1',count=0x249000,offset=0xde4360+shift).reshape(-1,4).astype(int)
 for j in [0,1,2]:
  ids=x[:,j]*256+x[:,j+1]
  for k in set(range(4))-{j,j+1}:
   n=x[:,k];m=x[:,6-2*j-1-k]
   hits=(ids>=1)&(ids<2000)&(n>=1)&(n<=100)&(m>0)&(m<20)
   ok=hits&np.roll(hits,-1)&np.roll(hits,-2)&np.roll(hits,-3)&np.isin(ids,[175,176,214,215,222,223])
   if ok.sum()>=4:
    i=np.flatnonzero(ok);print(shift,j,k,len(i),[hex(0xde4360+shift+y*4) for y in i[:4]])
    for y in i[:2]:print([(n[t].item(),names[ids[t]]) for t in range(y,y+4) if ids[t]<len(names)])
