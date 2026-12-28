"""Use the v20 Gigginox silhouette with gold hide and violet membranes."""
from paths4 import *
from ref import tools_tex as tex
import numpy as np
from runtime_bale import CELL
def icon():
 for typ,s in [('sd',72),('hd',144)]:
  key=f'romfs/nativeNX/mhgu_de/micon_{typ}.tex'
  raw=(src/key).read_bytes()
  w,h,b,bh,off,size=tex.gu_layout(512*(s//72),512*(s//72),1,'bc3')[0]
  atlas=tex.deswizzle(raw[24:],w,h,b,bh)
  a=tex.decode(raw)
  original=a[5*s:6*s,6*s:7*s]
  palette=np.array([[148,211,198],[107,170,165],[198,32,0],[165,109,189],[114,56,135],[82,69,57],[49,45,40]],int)
  gold=np.array([[246,202,73],[189,132,43],[93,59,147],[83,224,222],[35,122,140],[76,57,48],[46,38,49]],'u1')
  closest=np.argmin(((original[:,:,None,:3].astype(int)-palette)**2).sum(-1),axis=-1)
  recolor=original.copy()
  recolor[:,:,:3]=gold[closest]
  y,x=divmod(CELL-196,7);y*=s;x*=s
  tile=tex.bc_encode(recolor,'bc3').reshape(s//4,s//4,16)
  atlas[y//4:(y+s)//4,x//4:(x+s)//4]=tile
  z=raw[:24]+tex.swizzle(atlas,16,bh)
  r=tex.decode(z)
  diff=np.any(r!=a,axis=2);diff[y:y+s,x:x+s]=False
  assert not diff.any()
  assert np.array_equal(r[y:y+s,x:x+s,3],original[:,:,3])
  emit(key,z)
  print('PASS',typ,'atlas only cell',CELL-196,'changed, alpha preserved')
if __name__=='__main__':icon()
