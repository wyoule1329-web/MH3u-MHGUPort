from files import *
from runtime import asm
import capstone as cp,re,sys
b=zipfile.ZipFile('CoastalVolcanoV2.zip').read(ROOT+'exefs/subsdk1')[256:]
md=cp.Cs(cp.CS_ARCH_ARM,cp.CS_MODE_ARM)
def dis(a,z=13):
 for e in md.disasm(b[a:a+4*z],a):print('%06x'%e.address,e.mnemonic,e.op_str)
def find(p):
 return [i.start() for i in re.finditer(re.escape(p),b)]
def refs(target):
 for i in range(0,0x17c000,4):
  v=struct.unpack_from('<I',b,i)[0]
  if v>>24 in (0xea,0xeb) and (target-i-8)//4&0xffffff==v&0xffffff:yield i
if __name__=='__main__':
 if len(sys.argv)>1:
  for k in sys.argv[1:]:
   if ':' in k:addr,num=k.split(':');dis(int(addr,16),int(num))
   elif k.startswith('r'):print([hex(i)for i in refs(int(k[1:],16))])
   else:dis(int(k,16))
 else:
  for src in ['movw r0, #0x73e0','add r1,r2,r3,lsl #1','str r1,[r0,#0x6c]']:
   print(src,[hex(i)for i in find(asm(0,src))][:20])
  for i in range(0,0x17c000,4):
   v=struct.unpack_from('<I',b,i)[0]
   if (v&0xfff00fff)==0xe3000068 and b[i+4:i+8]==asm(0,'movt r%d,#7'%((v>>12)&15)):print(hex(i))
   if (v&0xfffffff)==0x189e30-(i+4):print('literal',hex(i))
   if (v&0xffffff00)==0x189e00:print('abs',hex(i))
