import os
from pathlib import Path as P
from struct import unpack_from as up,pack as pk,iter_unpack as it
from zipfile import ZipFile
from arcpack import read,build
import capstone,glob
md=capstone.Cs(capstone.CS_ARCH_ARM,0)
b=P('prior/exefs/subsdk1').read_bytes()
a=b[256:]
def dis(pc,n=12,d=a):
 for x in md.disasm(d[pc:pc+4*n],pc):print('%06x'%x.address,x.mnemonic,x.op_str)
def gmd(d):return d[-up('<I',d,32)[0]:].decode().split(chr(0))[:-1]
def aszip(z):return {k.split('romfs/nativeNX/',1)[-1]:k for k in z.namelist() if 'romfs/nativeNX/' in k and not k.endswith('/')}
gz=ZipFile(os.environ.get('GIGGI_ROM','base/rom.zip'))
az=ZipFile(os.environ.get('GIGGI_V4','base/v4.zip'))
gs=aszip(gz);vs=aszip(az)
def g(k):return gz.read(gs[k])
overlay=ZipFile(os.environ.get('GIGGI_JHEN','base/Jhen-G4-v6-Update.zip'));cache=aszip(overlay);vs.update(cache)
def v(k):return overlay.read(cache[k]) if k in cache else az.read(vs[k])
def ext(q):return f'loc/quest/questData/questData_{q:07d}.ext'
def quest(q):return f'loc/arc/quest/q{q:07d}.arc'
def arc(q):return read(v(quest(q)))[1]
if __name__=='__main__':
 import sys
 for x in sys.argv[1:]:
  pc,_,n=x.partition(':');dis(int(pc,16),int(n or '14'))
