from inputs import BASE, ROM
from pathlib import Path as P
from struct import unpack_from as up,pack as pk,iter_unpack as it
from zipfile import ZipFile
from arcpack import read,build
import capstone,glob
md=capstone.Cs(capstone.CS_ARCH_ARM,0)
b=P('base/subsdk1').read_bytes()
a=b[256:]
def dis(pc,n=12,d=a):
 for x in md.disasm(d[pc:pc+4*n],pc):print('%06x'%x.address,x.mnemonic,x.op_str)
def gmd(d):return d[-up('<I',d,32)[0]:].decode().split(chr(0))[:-1]
def aszip(z):return {k.split('romfs/nativeNX/',1)[-1]:k for k in z.namelist() if 'romfs/nativeNX/' in k and not k.endswith('/')}
gz=ZipFile(ROM)
az=ZipFile(BASE)
gs=aszip(gz);vs=aszip(az)
def g(k):return gz.read(gs[k])
def v(k):return az.read(vs[k])
def ext(q):return f'loc/quest/questData/questData_{q:07d}.ext'
def quest(q):return f'loc/arc/quest/q{q:07d}.arc'
def arc(q):return read(v(quest(q)))[1]
if __name__=='__main__':
 import sys
 for x in sys.argv[1:]:
  pc,_,n=x.partition(':');dis(int(pc,16),int(n or '14'))
