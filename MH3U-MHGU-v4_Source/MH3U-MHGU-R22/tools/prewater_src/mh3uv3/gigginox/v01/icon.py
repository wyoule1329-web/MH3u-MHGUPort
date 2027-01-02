from basegear import *
import subprocess,shutil
def icon():
 source=tex.decode(gx.gu(next(d for k,t,d in w.cafe('arc/ID/ID_cock_eng.arc') if t==T and k.endswith('td_icon_m_ID_eng'))))[224:336,896:1008]
 for typ,s in [('hd',144),('sd',72)]:
  path=f'mhgu_de/micon_{typ}.tex'
  raw=v(path);width=tex.parse(raw)['width']
  _,_,_,bh,_,_=tex.gu_layout(width,width,1,'bc3')[0]
  orig=tex.deswizzle(raw[24:],width//4,width//4,16,bh).copy()
  ix=((np.arange(s)+.5)*112//s).astype(int)
  tile=tex.bc_encode(source[ix[:,None],ix],'bc3').reshape(s//4,s//4,16)
  y,x=5*s,6*s
  before=tex.decode(raw)
  assert np.array_equal(before[y:y+s,2*s:3*s],before[y:y+s,x:x+s])
  orig[y//4:(y+s)//4,x//4:(x+s)//4]=tile
  r=raw[:24]+tex.swizzle(orig,16,bh)
  img=tex.decode(r)
  val=img[y:y+s,x:x+s]
  assert np.abs(source[ix[:,None],ix].astype(float)-val).mean()<10
  if s==144 and shutil.which('magick'):subprocess.run(['magick','-size','144x144','-depth','8','rgba:-','-strip','Gigginox.png'],input=val.tobytes(),check=True)
  diff=np.any(img!=before,axis=2);diff[y:y+s,x:x+s]=False;assert not diff.any()
  save(path,r)
if __name__=='__main__':icon()
