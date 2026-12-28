from qmap import *
if __name__=='__main__':
 entries=sorted((v[2],v[3]) for k,v in idx.items() if '/nativeNX/loc/arc/quest/q' in k and k.endswith('.arc'))
 print(len(entries),sum(i[1]for i in entries),entries[-1][0]-entries[0][0])
 for q in (11199,11278,11251,11150):
  for n,t,b in qq(q):
   if 'emSetList/z_' not in n:continue
   for a in range(1,15):
    o=f.u(b,8+4*(a-1))
    if not o:continue
    for i in range(f.h(b,o+8)):
     k=o+10+36*i
     if f.h(b,k)==0x1031:print(q,a,struct.unpack_from('<H10B3fIHHI',b,k))
 for val in (92,98):
  a=np.frombuffer(v9,'<u4',1589248//4,256)
  print([hex(int(i)*4)for i in np.where((a&0xfff00fff)==(f.u(asm(0,f'ldrh r1,[r0,#{val}]'))&0xfff00fff))[0] if i*4<0x35000])
