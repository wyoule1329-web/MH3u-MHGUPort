from check6 import *
import capstone
core=zipfile.ZipFile(packs[0])
def v6(n):return core.read(ROOT+n) if ROOT+n in core.NameToInfo else live(n)
raw=v6(f.SUB)
def dis(a,l):
 b=raw[256:]
 for i in capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM).disasm(b[a:a+l],a):print(f'{i.address:x}',i.mnemonic,i.op_str)
