from paths4 import *
import gx,numpy as np
from gx import tex
def cafe_mips(raw):
 # The Wii U source has one macro-tiled base level and ten smaller levels.
 # Microtiles below 32 blocks are padded to an 8x8-block tile.
 cursor=16
 for level in range(11):
  w=max(1,256>>level); padded=max(8,w)
  cnt=padded*padded; block=np.frombuffer(raw,'u1',8*cnt,cursor).reshape(cnt,8)
  cursor+=cnt*8
  order=gx.order(padded,padded,8)
  assert np.array_equal(np.sort(order.reshape(-1)),np.arange(cnt))
  src=block[order[:w,:w]]
  # RGB endpoints and selectors can be transferred directly from BC1 to
  # the color half of BC3. Check that no punch-through is present.
  assert np.all(src.view('<u2')[:,:,0]>=src.view('<u2')[:,:,1])
  assert np.array_equal(tex.bc1_decode(src.reshape(-1,8)),tex.bc1_decode(src.reshape(-1,8),False))
  yield src
 assert cursor==len(raw)
def target_blocks(raw):
 meta=tex.parse(raw)
 assert (meta['width'],meta['height'],meta['mips'],tex.FMT_GU[meta['fmt']])==(1024,1024,11,'bc3')
 for w,h,b,bh,off,size in tex.gu_layout(1024,1024,11,'bc3'):
  yield tex.deswizzle(meta['data'][off:off+size],w,h,b,bh),bh
def charged(a):
 # Cold blue-white capacitor shell. Only touches the v6 bomb UV tile.
 y=a.copy()
 z=y[:,:,:3].astype(float)@np.array([.32,.51,.17])
 y[:,:,:3]=np.clip(z[:,:,None]*[.50,1.15,1.13]+[5,40,82],0,255)
 y[:,:,3]=255
 return y
def skin(R,source):
 mrl=R[5][2]
 for dst,idx in [(3,1),(0,4)]:
  name,kind,old=R[dst]
  data=bytearray()
  for mip,((block,bh),bc1) in enumerate(zip(target_blocks(old),cafe_mips(source[idx][2]),strict=True)):
   # Preserve the model's independent sac UV island. All remaining
   # color endpoints and selectors come directly from em052.
   block[:,:,8:]=bc1
   if mip<3:
    s=96>>mip;y=816>>mip;x=736>>mip
    tile=tex.decode(old)[816:912,736:832]
    a=charged(tile)
    for j in range(mip):a=tex.mip_chain(a,2)[1]
    block[y//4:(y+s)//4,x//4:(x+s)//4]=tex.bc_encode(a,'bc3').reshape(s//4,s//4,16)
   block[:,:,:2]=255;block[:,:,2:8]=0
   data+=tex.swizzle(block,16,bh)
  assert len(data)==len(old)-64
  newname=name.replace('_gg17_', '_bg01_')
  assert name!=newname and mrl.count(name.encode())==1
  mrl=mrl.replace(name.encode(),newname.encode())
  R[dst]=newname,kind,old[:64]+bytes(data)
 change(R,5,mrl)
