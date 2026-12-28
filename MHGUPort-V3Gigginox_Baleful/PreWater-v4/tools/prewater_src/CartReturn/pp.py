from elf import *
import capstone as cs
md=cs.Cs(cs.CS_ARCH_PPC,cs.CS_MODE_32|cs.CS_MODE_BIG_ENDIAN)
text_base=0x2000000-0x1a0
def dis(o,size=112):
 for i in md.disasm(b[o-text_base:o-text_base+size],o):print(f'{i.address:08x}',i.mnemonic,i.op_str)
def uses(o,size=1):
 low=o+bias
 hi=(low+32768)>>16
 arr=np.frombuffer(b,'>u4',0xde126c//4,0x1c0)
 offsets=np.where((arr&0xfc1fffff)==(0x3c000000+hi))[0]
 for k in offsets:
  r=arr[k]>>21&31
  for j in range(k+1,k+18):
   ins=int(arr[j]);addr=(hi<<16)+((ins+32768&65535)-32768)
   if (ins>>16&31)==r and low<=addr<low+size*2:
    yield 0x2000020+4*int(k),0x2000020+4*int(j),addr-bias
if __name__=='__main__':
 for o,sz in [(0xdf94d8,1),(0xdfa02c,1),(0xe0aec0,0x760),(0xfb136c,8),(0xfb0650,256),(0xfa9620,32)]:
  print(hex(o),[tuple(hex(j)for j in i)for i in uses(o,sz)][:12])
