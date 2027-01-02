from wii import *
import numpy as np,functools
from ref import tools_tex as tex
def info(d):
 h=u('>I',d,8)[0]
 return (h>>13)&8191,h&8191,d[13]
@functools.lru_cache(None)
def order(w,h,b=16,sw=0):
 y,x=np.indices((h,w))
 if b==16:sub=(y&1)+((x&7)<<1)+((y&6)<<3)
 elif b==8:sub=(x&1)+((y&1)<<1)+((x&6)<<1)+((y&6)<<3)
 elif b==4:sub=(x&3)+((y&1)<<2)+((x&4)<<1)+((y&6)<<3)
 if w<32 or h<16:return ((y//8)*(max(w,8)//8)+(x//8))*64+sub
 bp=(((y>>3)^(x>>3))&1)+2*(((y>>5)^(x>>3))&1)+4*(((y>>4)^(x>>4))&1)
 offset=(sub+((x//32)+(w//32)*(y//16))*64)*b
 return (((offset&-256)<<3)|(offset&255)|((bp^sw)<<8))//b
def linear(d,b=16,sw=0):
 w,h,t=info(d)
 x,y=(w,h) if b==4 else (w//4,h//4)
 if (x,y,b)==(16,16,8) and len(d)==7184:
  # 64-square Cafe BC1 also occupies a full macro tile at mip zero.
  return np.frombuffer(d[16:4112],np.uint8).reshape(-1,8)[order(32,16,8,sw)[:,:16]]
 if (x,y,b)==(16,16,16) and len(d)==14352:
  # 64-square Cafe BC3 uses a full macro tile at mip zero.
  return np.frombuffer(d[16:8208],np.uint8).reshape(-1,16)[order(32,16,16,sw)[:,:16]]
 return np.frombuffer(d[16:16+max(x,8)*max(y,8)*b],np.uint8).reshape(-1,b)[order(x,y,b,sw)]
def gu(d,fmt='bc3'):
 x,y,t=info(d)
 b={'bc3':16,'bc1':8,'rgba8':4}[fmt]
 v=linear(d,b)
 _,_,_,bh,o,n=tex.gu_layout(x,y,1,fmt)[0]
 return tex.gu_header(x,y,1,tex.GU_FMT[fmt],[0],n)+tex.swizzle(v,b,bh)
