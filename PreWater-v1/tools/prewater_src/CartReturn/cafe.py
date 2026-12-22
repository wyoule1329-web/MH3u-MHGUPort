from elf import *
def stage_init(fn):
 k=fn-0x2000000+0x1a0
 assert b[k:k+2]==b'\x3c\x60'
 a=(struct.unpack_from('>H',b,k+2)[0]<<16)+struct.unpack_from('>h',b,k+6)[0]-bias
 pos=ptr(ptr(a+4))
 regs={}; flt={};values={}
 for op in range(k+12,k+0x800,4):
  w=struct.unpack_from('>I',b,op)[0]
  if w==0x4e800020:break
  rt=w>>21&31;ra=w>>16&31
  imm=struct.unpack_from('>h',b,op+2)[0]
  if w>>26==15:regs[rt]=imm<<16
  elif w>>26==14:regs[rt]=regs[ra]+imm
  elif w>>26==48:
   o=regs[ra]+imm-bias
   flt[rt]=struct.unpack_from('>f',b,o)[0]
  elif w>>26 in (52,53):
   values[regs[ra]+imm-bias]=flt[rt]
   if w>>26==53:regs[ra]+=imm
  else:print('unhandled',hex(op),hex(w));break
 return a,[(ptr(ptr(a+4)+4*j),[values.get(ptr(ptr(a+4)+4*j)+k)for k in range(0,48,4)])for j in range(b[a])]
if __name__=='__main__':
 for fn in [0x21fb3a4,0x21fb730,0x21fc164,0x21fc3e4,0x21fc64c,0x21fc91c,0x21fdd70,0x21fde28,0x21fdee0,0x21fdf90,0x21fe008,0x21fe118]:
  a,z=stage_init(fn)
  print(hex(a),len(z),hex(z[0][0]),z[0][1],z[1][1])
