from wii import *
from mod import *
def rodata():
 raw=A.read(next(k for k in A.files if k.endswith('.rpx')))
 assert raw[:4]==b'\x7fELF'
 for j in range(u('>H',raw,48)[0]):
  arr=u('>10I',raw,u('>I',raw,32)[0]+40*j)
  _,typ,flags,addr,p,n,*_=arr
  if typ!=1 or n<20000:continue
  data=raw[p:p+n]
  if flags&0x8000000:data=zlib.decompress(data[4:])
  yield addr,data
def txt(d):return d[-up('>I',d,32)[0]:].decode(errors='replace').split(chr(0))
