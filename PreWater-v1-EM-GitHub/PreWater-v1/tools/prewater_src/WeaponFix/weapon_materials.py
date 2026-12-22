"""Rebuild the 27 MH3U weapons using per-draw materials and native GU programs."""
from wbase import *

# Original GU material programs. Use solid shader code on opaque pieces, and
# only use the alpha test where the source MRL explicitly requests it.
DONORS={
 'plain':(7,101,'ken101','XfB__0__m00_swo101_bm_'),
 'metal':(7,101,'ken101','XfB__E0__m00_swo101_env_'),
 'cut':(9,147,'gun147','XfBA0__m00_gun001_'),
 'metal_cut':(12,134,'hue134','XfBA_E0__m00_hue001_env_'),
 'glow':(9,147,'gun147','XfB__m00_gun001_emi_')}
@lru_cache(None)
def native(k,i):
 return list(arc((gu/f'arc/weapon/w{k:02}/{i:03}.arc').read_bytes()))
def donor(kind):
 k,i,model,name=DONORS[kind]
 lib,=[lib for n,lib in select(native(k,i),MRL).items()if n.endswith('/'+model)]
 (w,cmds,_,block),=[r for r in mats(lib)if r[0][1]==crc(name)]
 assert not w[12] and not w[14]
 cut=kind.endswith('cut')
 assert bool(w[7] & 0x1000000)==cut
 if kind!='glow':
  assert [v for a,v,t in cmds if v in (0x171dd572,0x8e54a573)]==[0x8e54a573 if cut else 0x171dd572]
 return w,cmds,bytearray(block)

def linear_blocks(data):
 # Preserve the original BC2 colour endpoints and indices. Only the
 # four-bit alpha and the mip levels need to be encoded for BC3.
 addrlib=cafe_tex.__globals__['addrlib']
 hdr=int.from_bytes(data[8:12],'big');w,h=hdr>>13&8191,hdr&8191
 fmt={11:0x31,12:0x32}[data[13]]
 info=addrlib.getSurfaceInfo(fmt,w,h,1,1,4,0,0)
 blocks=addrlib.deswizzle(w,h,1,fmt,0,1,info.tileMode,0,info.pitch,info.bpp,0,0,data[16:])
 stride=8 if fmt==0x31 else 16
 return np.frombuffer(blocks,'u1',count=(w*h//16)*stride).reshape(h//4,w//4,stride)
def image(data,mode):
 src=cafe_tex(data)
 if mode=='solid':src[:,:,3]=255
 if mode=='gloss':
  src=np.repeat(src[:,:,3:],4,axis=2);src[:,:,3]=255
 fmt={'solid':23,'mask':23,'gloss':25,'sphere':19}[mode]
 template,=[t for t in select(native(12,134),TEX).values()if tex.parse(t)['fmt']==fmt]
 result=encode(template,src)
 if mode=='gloss':return result
 h=tex.parse(result)
 w,ht,bpp,bh,off,size=tex.gu_layout(h['width'],h['height'],h['mips'],tex.FMT_GU[fmt])[0]
 assert off==0
 new=tex.deswizzle(h['data'][:size],w,ht,bpp,bh).copy()
 old=linear_blocks(data)
 assert new.shape==old.shape
 new[:,:,-8:]=old[:,:,-8:]
 start=len(result)-len(h['data'])
 result=result[:start]+tex.swizzle(new,bpp,bh)+result[start+size:]
 # Rounding from different BC decoders can differ by one unit.
 assert np.max(np.abs(teximg(result)[:,:,:3].astype(int)-src[:,:,:3]))<=1
 return result

def genlib(records,images):
 nm=len(records);nt=len(images)
 start=28+76*nt
 header=struct.pack('<4s6I',b'MRL\0',34,nm,nt,0xb2d34c60,28,start)
 offset=(start+60*nm+15)&~15
 padding=bytes(offset-(start+60*nm))
 assert len(set(w[1]for w,block in records))==nm
 for w,block in records:
  assert len(block)==w[2]
  w[13]=offset;offset+=len(block)
 assert all(len(k)<64 for k in images)
 labels=b''.join(struct.pack('<3I64s',TEX,0,0,n.replace('/','\\').encode())for n in images)
 result=header+labels+b''.join(struct.pack('<15I',*w)for w,block in records)+padding+b''.join(block for w,block in records)
 assert len(result)==offset
 return result

def rebuild(source,path):
 orig=crows(source);old=arows(path)
 models=select(old,MOD);cftex=select(orig,TEX);cflib=select(orig,MRL)
 base,=[k for k in select(old,TEX)if '/common/'not in k and k.endswith('_BM')]
 stem=base[:-3]
 imgs={};out={}
 def convert_tex(label,mode):
  key=stem+{'solid':'_BM','mask':'_cut_BM','gloss':'_BM+A','sphere':'_'+label.split('/')[-1]}[mode]
  if key not in imgs:imgs[key]=image(cftex[label],mode)
  return key
 for n,raw in select(orig,MOD).items():
  logical=n.split('/')[-1][:-3]
  dest,=[dn for dn in models if dn.split('/')[-1][:-3]==logical]
  cf=equip.le(raw)
  converted=bytearray(equip.mod4u2gu.convert(cf,edges=True))
  m=mod.parse(converted);before=mod.parse(models[dest])
  assert m['vb']==before['vb'] and m['ib']==before['ib']
  assert m['material_names']==mod.parse(cf)['material_names']
  # Keep one GU material per Cafe material. The previous transplant folded
  # meshes together if there was no donor slot of the same class.
  ids={};table=m['offsets']['materials']
  for i,name in enumerate(m['material_names']):
   new=name+'p'+path[-10:-8]+'_'+path[-7:-4]+'_'+logical
   assert len(new)<128 and crc(name)not in ids
   converted[table+128*i:table+128*(i+1)]=new.encode().ljust(128,b'\0')
   ids[crc(name)]=(name,new)
  assert names(converted)==[pair[1]for pair in ids.values()]
  records=[];local={}
  def use(key):
   if key not in local:local[key]=len(local)+1
   return local[key]
  for oldw,commands,labels,_ in mats(cflib[n],True):
   if oldw[1]not in ids:continue
   oldname,newname=ids[oldw[1]]
   refs={tag:v for a,v,tag in commands}
   albedo=labels[refs[0xcd06f189]];sphere=labels[refs[0xe88e618a]]
   assert albedo.endswith('_BM') and '/common/'not in albedo
   cut=bool(oldw[7]&8)
   assert cut==oldname.startswith('XfBA')
   kind=('metal_cut'if cut else 'metal')if sphere else ('cut'if cut else 'glow' if '_emi_'in oldname else 'plain')
   w,cmds,data=donor(kind)
   w[1]=crc(newname)
   if cut:w[7]=(w[7]&~0xff00)|(((oldw[7]>>16)&255)<<8)
   main=use(convert_tex(albedo,'mask' if cut else 'solid'))
   for j,(a,v,tag) in enumerate(cmds):
    if a&15!=3:continue
    if a==0x371dcdc3:index=main
    elif a==0x382dcdc3:
     assert sphere
     index=use(convert_tex(sphere,'sphere'))
    else:
     assert a==0x385dcdc3
     index=main if kind=='cut' else use(convert_tex(albedo,'gloss'))
    struct.pack_into('<I',data,12*j+4,index)
   records.append((w,data))
  assert len(records)==len(ids)
  out[dest,MRL]=genlib(records,local)
  out[dest,MOD]=bytes(converted)
 assert len(out)==2*len(models)
 # Preserve all external paths and the original MOD/MRL loading sequence.
 ordered=[(k,TEX,v)for k,v in imgs.items()]
 ordered.extend((k,t,out[k,t])for k,t,d in old if t!=TEX)
 return pack(ordered)

if __name__=='__main__':
 total=0
 for src,path in weapons():
  raw=rebuild(src,path);total+=len(raw)
  print(path[-11:],len(raw))
 print(total)
