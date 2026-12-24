from venom import *
b=ELF.read_bytes()
x=np.frombuffer(b,'u1')
for j in range(8,49):
 i=np.flatnonzero(x==99)
 i=i[(i>0xde4360)&(i+54*j<len(x))]
 for k in [3,5,42,43,44,49,50,51,52,53,54]:i=i[x[i+k*j]==99]
 if len(i):print(j,len(i),[hex(t)for t in i[:4]])
for i in set([b.find((k).to_bytes(4,'big')+ (k*10).to_bytes(4,'big'),0xde4360) for k in (770,280,40,14,7,27,5)]):
 print(hex(i),b[i-12:i+30].hex(' ',2))
