"""Restore the supplied MH3U Great Baggi portrait only in its own atlas cell."""
from base import *
from build import encode,resize
from PIL import Image
import numpy as np
def sheet(sd):return NX+'mhgu_de/micon_'+sd+'.tex'
def tile(t,i):
 s=len(t)*9//64;y,x=divmod(i,7)
 return t[s*y:s*(y+1),s*x:s*(x+1)]
def error(a,b):
 def small(x):
  p=x.astype('f')/255
  p[:,:,:3]*=p[:,:,3:4]
  return p.reshape(8,len(x)//8,8,len(x)//8,4).mean((1,3))
 return np.abs(small(a)-small(b)).mean()
def icon(name):
 return np.asarray(Image.open(project/'.github/icons'/(name+'.png')).convert('RGBA'))
def pictures():
 out={}
 for kind,s in [('sd',72),('hd',144)]:
  path=sheet(kind); raw=get(path)
  assert tex.parse(raw)['mips']==1
  a=np.array(tex.decode(raw))
  old=tile(a,32)
  assert error(old,icon('Baggi'))<.04 and error(old,icon('Great_Baggi'))>.08
  # Tile 32 is column four of row four. It is BC block aligned.
  y=x=4*s
  old[:]=resize(icon('Great_Baggi'),s,s)
  w,h,bpp,bh,_,_=tex.gu_layout(len(a),len(a),1,'bc3')[0]
  src=tex.deswizzle(raw[24:],w,h,bpp,bh)
  temp=tex.deswizzle(encode(raw,a)[24:],w,h,bpp,bh)
  cell=np.s_[y//4:(y+s)//4,x//4:(x+s)//4]
  src[cell]=temp[cell]
  b=raw[:24]+tex.swizzle(src,bpp,bh)
  assert len(b)==len(raw)
  actual=tex.decode(b)
  assert error(tile(actual,32),icon('Great_Baggi'))<.035
  before=np.array(tex.decode(raw))
  tile(before,32)[:]=tile(actual,32)
  assert np.array_equal(before,actual)
  assert np.array_equal(tile(actual,41),tile(actual,37))
  out[path]=b
  print(kind,'Great Baggi cell replaced. All other pixels match V2.')
 return out
if __name__=='__main__':pictures()
