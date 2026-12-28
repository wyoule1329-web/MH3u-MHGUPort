from refs import *
for i in (45,56):
 d=v.data(i)[0x3aabba02]
 for group in range(3):
  n,x=struct.unpack_from('>II',d,16+group*16)
  for j in range(n):
   l,o=struct.unpack_from('>II',d,x+16*j)
   b=d[o:o+l]
   if i==45 and b'\x2a\x01\x05' in b:print(i,group,j,b.split(b'\x2a\x01\x05')[-1][:175].hex())
 print('3u',[(n,hex(t),len(b))for n,t,b in mon(i) if n.startswith('enemy/')][:15])
for m in ('em016_00','ems011_00','em047_00','em085_02'):
 for n,t,b in mon(m):
  if t==0x70bb64ba:
   print(m,n)
   for j in range(f.u(b,8)):
    c=b[16+j*32:48+j*32]
    if any(c[8:11]+c[12:16]):print(j,c.hex(' '))
  if 'hagi_s4' in n:print(n,b[:90].hex())
