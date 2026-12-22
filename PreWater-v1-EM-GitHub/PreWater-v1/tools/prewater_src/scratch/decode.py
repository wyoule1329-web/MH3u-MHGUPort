from three import *
from data import *
import sys
sys.path.insert(0,'scratch/gx/addrlib')
import addrlib
import texture2ddecoder as td,numpy as np
from PIL import Image
def cafe(p,mode=4,sw=0):
 v=int.from_bytes(p[8:12],'big');w=(v>>13)&8191;h=v&8191
 fmt=0x31 if p[13]==11 else 0x32
 surf=addrlib.getSurfaceInfo(fmt,w,h,1,1,mode,0,0)
 d=addrlib.deswizzle(w,h,1,fmt,0,1,surf.tileMode,sw,surf.pitch,surf.bpp,0,0,p[16:])
 if fmt==0x31:raw=td.decode_bc1(d,w,h)
 else:
  raw=td.decode_bc3(d,w,h)
 arr=np.frombuffer(raw,np.uint8).reshape(h,w,4)[:,:,[2,1,0,3]].copy()
 if fmt==0x32:
  a=np.frombuffer(d,np.uint8,count=w*h).reshape(-1,16)[:,:8]
  arr[:,:,3]=(np.stack([a&15,a>>4],-1)*17).reshape(h//4,w//4,4,4).transpose(0,2,1,3).reshape(h,w)
 return arr
if __name__=='__main__':
 for i in [59,61]:
  n,t,p=next(arc3(pull('arc/enemy/em%03d.arc'%i)))
  a=cafe(p)
  print(i,a.shape,a.mean((0,1)),flush=True)
  Image.fromarray(a[:,:,:3]).resize((320,480)).save(f'scratch/{i}.png')
 for i in [0,4]:
  f=Path('scratch/gu/nativeNX/arc/enemy/em037_0%d.arc'%i).read_bytes()
  a=tex.decode(next(b for n,t,b in port.arc(f) if n.endswith('_BM')))
  Image.fromarray(a[:,:,:3]).resize((320,320)).save(f'scratch/gu{i}.png')
