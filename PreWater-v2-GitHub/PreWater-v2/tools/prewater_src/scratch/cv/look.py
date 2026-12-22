from explore import *
e=ELF.read_bytes();d=0x10000000-0xde4360
def u(o):return struct.unpack_from('>I',e,o)[0]
def dump(o,n=6):
 for j in range(o,o+16*n,16):
  print(hex(j),*['@%x'%(u(k)-d) if 0xf00000<=u(k)-d<0x1090000 else '%08x'%u(k) for k in range(j,j+16,4)])
if __name__=='__main__':
 dump(0xfb0650);dump(0xfb1730);dump(0xfab038,3);dump(0xfba38c,4)
 for n in (0xfa9620,0xfaad00,0xfaad30,0xfab038,0xfab158,0xfb0650,0xfb1730,0xfba38c,0xfba3e8):
  print(hex(n),[hex(i) for i in range(0xf90000,0xfc0000,4) if u(i)==n+d])
