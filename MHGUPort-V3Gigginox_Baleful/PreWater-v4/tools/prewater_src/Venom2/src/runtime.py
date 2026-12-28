"""Quest-scoped extension for the supplied MH3uPort subsdk1 only. ARMv7, little endian."""
from hashlib import sha256
import struct
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

ORIGINAL='ff5f9196f040cc8b24de3654beb43be116a118604bad28f9687567d4dd5fe939'
Q=11199
CTX=0x24d348
from roster import RANK,OWN
HUNTS={q:{11:11102,12:11201,13:11301,14:11405}[r] for q,r in RANK.items()}
assert sorted(HUNTS)==list(range(11278,11293))
UNLOCK={Q:11102,**HUNTS}
BLACK=11292
SAND=0x24d400
# Keep quest IDs in the free group-11 range. Board rank comes from questData.
def match(reg,tmp):
    return f'movw {tmp},#11278\nsub {tmp},{reg},{tmp}\ncmp {tmp},#14\nmovwls {reg},#{Q}\n'
ASM=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(addr,src):
    return bytes(ASM.asm(src,addr)[0])

def relative(reg,here,target):
    delta=(target-here-16)&0xffffffff
    return f'movw {reg}, #{delta & 65535}\nmovt {reg}, #{delta>>16}\nadd {reg}, pc, {reg}\n'
