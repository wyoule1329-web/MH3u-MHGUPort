"""ARM assembler and known offsets for the user's MHGU 1.4 Gigginox module."""
from hashlib import sha256
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
NS='exefs/subsdk1'
START=0x180d80
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def digest(data):
    return sha256(data).hexdigest()
def assemble(pc,text):
    return bytes(ks.asm(text,pc)[0])
def native(offset):
    return f'movw ip, #{offset&65535};movt ip, #{offset>>16};add ip,ip,r6;blx ip'
