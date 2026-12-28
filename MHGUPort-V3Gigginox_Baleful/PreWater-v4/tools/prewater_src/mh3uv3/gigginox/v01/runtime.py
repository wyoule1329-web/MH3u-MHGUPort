import struct
from pathlib import Path
from hashlib import sha256
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
K=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(pc,lines):
 return bytes(K.asm(lines,pc)[0])
