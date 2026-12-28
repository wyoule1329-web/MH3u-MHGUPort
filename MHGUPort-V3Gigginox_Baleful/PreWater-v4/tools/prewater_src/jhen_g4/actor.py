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
def bind(src,template,monster=False):
 x=tm.parse(src);y=tm.parse(template);d=bytearray(src)
 def role(s):
  return next((v for v in ['skin','sym','emi','add','env'] if '_'+v in s),'env' if '_E' in s.split('_m')[0] else 'base')
 def score(name,c):
  return (role(c) not in ('emi','add') or role(c)==role(name),role(c)==role(name),role(c) in ('base','env'),c.startswith('XfBA')==name.startswith('XfBA'),role(c)=='base','m00' in c)
 for j,name in enumerate(x['material_names']):
  p=x['offsets']['materials']+j*128
  idx=max(range(y['materials']),key=lambda i:score(name,y['material_names'][i]))
  d[p:p+128]=pk('128s',y['material_names'][idx].encode())
 return bytes(d)
def icon(h=False):
 d=next(d for k,t,d in w.cafe('arc/ID/ID_cock_eng.arc') if t==T and k.endswith('td_icon_m_ID_eng'))
 # Jhen Mohran, MH3U large-monster atlas.
 atlas=tex.decode(gx.gu(d))
 source=atlas[784:896,784:896] if h else atlas[336:448,672:784]
 for typ,s in [('hd',144),('sd',72)]:
  path=f'mhgu_de/micon_{typ}.tex'
  z=(ROOT/path).read_bytes() if h else v(path);r=tex.parse(z);width=r['width'];_,_,_,bh,_,_=tex.gu_layout(width,width,1,'bc3')[0]
  orig=tex.deswizzle(z[24:],width//4,width//4,16,bh).copy()
  ix=(np.arange(s)+.5)*112//s;ix=ix.astype(int)
  tile=tex.bc_encode(source[ix[:,None],ix],'bc3').reshape(s//4,s//4,16)
  y,x=(0,s) if h else (2*s,6*s)
  if h:assert np.array_equal(tex.decode(z)[:s,:s],tex.decode(z)[:s,s:2*s])
  else:assert tex.decode(z)[y:y+s,x:x+s,3].max()==0
  orig[y//4:(y+s)//4,x//4:(x+s)//4]=tile
  result=z[:24]+tex.swizzle(orig,16,bh)
  save(path,result)
if __name__=='__main__':icon()
