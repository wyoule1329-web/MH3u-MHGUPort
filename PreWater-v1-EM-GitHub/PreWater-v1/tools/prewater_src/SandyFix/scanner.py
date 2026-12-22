from now import *
import capstone as cs
md=cs.Cs(cs.CS_ARCH_ARM,cs.CS_MODE_ARM)
def scan(start,end):
 for i in md.disasm(v9[start+256:end+256],start):
  print(f'{i.address:x} {i.mnemonic} {i.op_str}')
if __name__=='__main__':
 print(hex(len(v9)))
 print([hex(i) for i in range(0,len(v9)-4,4) if f.u(v9,i)==0x1a9550][:15])
 scan(0x1530dc,0x154900)
