from nxmodel import *
import gx,re
from ref import tools_tex as tex
ROOT=P('Patch/romfs/nativeNX')
def save(k,d):
 p=ROOT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(d)
def savearc(k,rows):
 data=build(rows,6)
 assert read(data)[1]==rows
 save(k,data)
def nxtex(d,mips=True):
 w,h,f=gx.info(d);fmt={11:'bc1',12:'bc3'}[f]
 z=gx.gu(d,fmt)
 if not mips:return z
 n=max(w,h).bit_length()
 # Rebuild the mip tail in NX layout. Base blocks remain identical.
 img=tex.decode(z);chain=tex.mip_chain(img,2)
 val=tex.encode_gu(chain[1],fmt,n-1)
 lay=tex.gu_layout(w,h,n,fmt)
 assert len(z)-24==lay[0][-1] and len(val)-20-4*(n-1)==sum(k[-1] for k in lay[1:])
 size=sum(k[-1] for k in lay)
 return tex.gu_header(w,h,n,tex.GU_FMT[fmt],[l[4] for l in lay],size)+z[24:]+val[20+4*(n-1):]
