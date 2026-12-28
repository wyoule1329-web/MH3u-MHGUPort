from uro import *
for n,t,b in rows:
 if b[:4]==b'PEL\0':
  pos=8
  for j in range(3):
   nr=struct.unpack_from('<I',b,pos)[0];pos+=4
   for _ in range(nr):
    L=b[pos];k=b[pos+1:pos+1+L].decode().split('\\')[-1];pos+=L+3
    id,joint=struct.unpack_from('<Hh',b,pos+48)
    print(n[-1],j,k,id,joint,b[pos+52:pos+80].hex())
    pos+=160
 if b[:4]==b'PSL\0':
  print(n)
  for i,o in enumerate(np.frombuffer(b,'<u4',struct.unpack_from('<H',b,6)[0],8)):
   if not o:continue
   at=struct.unpack_from('<I',b,o+8)[0]
   mask,*ids=struct.unpack_from('<I32H',b,at)
   kinds=struct.unpack_from('<32I',b,at+68)
   print(i,[(kinds[x],ids[x])for x in range(32) if mask>>x&1])
