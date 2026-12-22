from explore import *
import capstone as c,sys
code=v8.read(ROOT+'exefs/subsdk1')[256:]; md=c.Cs(c.CS_ARCH_ARM,c.CS_MODE_ARM)
for arg in sys.argv[1:]:
 x,y=arg.split('-');a=int(x,16);z=int(y,16)
 for r in md.disasm(code[a:z],a):print(hex(r.address),r.mnemonic,r.op_str)
