from common import *
def barioth():
 b=one(arc(args.resident.read_bytes()),'HD_cmn_micon01_BM_MQ_NOMIP')
 # GU UI 125, local cell 27. Use its pixel grid and outline coverage.
 im=np.array(tex.decode(b)[3*72:4*72,6*72:7*72])
 rgb=im[:,:,:3].astype(float);r,g,b=rgb.transpose(2,0,1)
 active=im[:,:,3]>0
 def gradient(mask,lo,hi,x):
  blend=np.clip(x[mask,None],0,1)
  im[mask,:3]=np.rint((1-blend)*lo+blend*hi)
 spines=active&(b>r+14)&(b>g+14)
 tusk=active&(r>g+19)&(g>=b+10)
 hot=active&(r>g+65)&(g<b+10)
 main=active&~(spines|tusk|hot)
 gradient(spines,[62,35,13],[114,154,91],(g-36)/126)
 gradient(tusk,[108,39,14],[255,133,57],(r-117)/138)
 gradient(main,[82,46,23],[255,214,117],(r*0.45+g*0.55-65)/134)
 im[hot,:3]=[38,210,194]
 assert main.sum()>1200 and spines.sum()>260 and tusk.sum()>150
 return im
def icons():
 icon=barioth();out={}
 for path,s in [(SD,72),(HD,144)]:
  raw=current(path);sheet=np.array(tex.decode(raw))
  x,y=3*s,6*s
  tile=np.repeat(np.repeat(icon,s//72,0),s//72,1)
  assert sheet[y:y+s,x:x+s,3].sum()>500000
  sheet[y:y+s,x:x+s]=tile
  w,h,bpp,bh,_,_=tex.gu_layout(len(sheet),len(sheet),1,'bc3')[0]
  blocks=tex.deswizzle(raw[24:],w,h,bpp,bh)
  new=tex.deswizzle(encode(raw,sheet)[24:],w,h,bpp,bh)
  section=np.s_[y//4:(y+s)//4,x//4:(x+s)//4]
  blocks[section]=new[section]
  res=raw[:24]+tex.swizzle(blocks,bpp,bh)
  assert len(res)==len(raw)
  prev=np.array(tex.decode(raw));now=np.array(tex.decode(res))
  assert (now[y:y+s,x:x+s,3]==tile[:,:,3]).mean()>.98
  prev[y:y+s,x:x+s]=now[y:y+s,x:x+s]
  assert np.array_equal(prev,now)
  out[path]=res
 return out
if __name__=='__main__':
 a=tex.decode(icons()[HD]);Image.fromarray(a[864:1008,432:576]).save(D/'new.png')
