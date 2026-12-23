import struct,numpy as np,re
from pathlib import Path
b=Path('scratch/3u.elf').read_bytes()
bias=0x10000000-0xde4360
def ptr(o):return struct.unpack_from('>I',b,o)[0]-bias
def refs(o):return [i.start()for i in re.finditer(re.escape(struct.pack('>I',o+bias)),b) if i.start()%4==0]
def dump(o,size=64,step=16):
 for address in range(o,o+size,step):
  a=[]
  for k in range(address,address+step,4):
   w=ptr(k)+bias
   if 0xde4360<=ptr(k)<len(b):x='@%x'%ptr(k)
   elif 0x3ca00000<=w&0x7fffffff<0x48000000:x='%g'%struct.unpack_from('>f',b,k)[0]
   elif not w:x='.'
   else:x='%08x'%w
   a.append(x)
  print('%x'%address,*a)
if __name__=='__main__':
 for x in [0xe0b090,0xe0b148,0xfb0650,0xfb0690,0xfb0714,0xfab038]:print(hex(x),[hex(j)for j in refs(x)][:15])
 dump(0xfb0640,0xe0);dump(ptr(0xfb0650),64);dump(0xfb0714,72,24)
 dump(0xfaaf60,0xd8,24);dump(0xfab038,72,24)
