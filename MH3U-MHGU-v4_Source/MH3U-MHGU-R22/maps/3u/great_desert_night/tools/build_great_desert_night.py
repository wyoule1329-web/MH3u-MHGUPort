"""Private Great Desert variant. Preserve the ship, scripts and stage ID protocol."""
from actor import *
from ref import sdl
from PIL import Image

def light(d):
 s=sdl.parse(d)
 assert sdl.build(s)==d
 count=0
 for e in s['ents']:
  if e['kind']==2:obj=e['name'];continue
  if not e['times']:continue
  key=e['name']
  if key=='mLensFlare':sdl.set_values(s,e,[0]*len(e['times']));continue
  if e['kind']!=8 or not key.endswith('Color'):continue
  def tint(q):
   r,g,b,a=q
   if 'Fog'in obj:return (.105,.15,.29,a)
   if 'Bloom'in key:return (.38,.43,.60,a)
   if 'Hemi'in obj or 'hemi'in key or 'Ambient'in obj:
    return (.62*r,.72*g,.98*b,a)
   return (.48*r,.59*g,.86*b,a)
  sdl.set_values(s,e,[tint(q) for q in sdl.values(s,e)]);count+=1
 assert count>=8
 out=sdl.build(s);assert len(out)==len(d)
 return out

def moonlight():
 src=w.cafe('arc/stage/m20/m20a01.arc')
 def take(name):return next(d for k,t,d in src if k.endswith('-t-'+name+'_BM'))
 stars=tex.decode(nxtex(take('sorahosi'),False))
 moon=take('tuki')
 assert gx.info(moon)==(64,64,11) and len(moon)==7184
 block=np.frombuffer(moon[16:4112],np.uint8).reshape(-1,8)[gx.order(32,16,8)[:,:16]]
 disc=tex.from_blocks(tex.bc_decode(block.reshape(-1,8),'bc1'),16,16)
 return stars,disc

def texture(k,d,sky):
 stars,disc=sky
 h=tex.parse(d);fmt={19:'bc1',23:'bc3'}[h['fmt']]
 src=tex.decode(d)
 is_sky='_sora' in k or '_skyG' in k
 if is_sky:src=np.asarray(Image.fromarray(src).resize((512,256 if 'skyG01'in k else 512),Image.Resampling.BICUBIC))
 rgb=src[:,:,:3].astype(float)
 height,width=rgb.shape[:2]
 y,x=np.indices((height,width))
 if is_sky:
  depth=np.clip((rgb.mean(2)-135)/118,0,1)[:,:,None]
  rgb=[10,14,39]+depth*[52,59,83]
  if 'skyG01'in k:
   rgb+=np.clip((y/height-.5)*2,0,1)[:,:,None]*[11,14,17]
  star=np.tile(stars[:,:,:3].astype(float),(height//128,width//128,1))
  rgb+=np.maximum(star-[5,6,31],0)*(1-depth*.85)*.92
  # The ship sky uses four horizontal quads. Only material 4 uses
  # sora_BM, once. The showdown has one nine-vertex cap, skyG02.
  if k.endswith(('sora_BM','skyG02_BM')):
   cx,cy,rad=(.74,.42,.102) if '_sora'in k else (.72,.32,.075)
   u=(x/width-cx)/rad;v=(y/height-cy)/rad
   rgb+=np.exp(-1.05*(u*u+v*v))[:,:,None]*[44,57,78]
   z=disc[np.clip(((v+1)*32).astype(int),0,63),np.clip(((u+1)*32).astype(int),0,63),:3]
   rgb+=z*[.88,.98,1.03]
 elif 'enkei' in k:rgb=rgb*[.20,.25,.37]+[6,8,17]
 elif 'kiri' in k or 'kemuri' in k:rgb=rgb*[.34,.42,.59]
 elif 'jimen'in k or 'rock'in k:rgb=rgb*[.42,.55,.86]+[5,6,11]
 else:rgb=rgb*[.64,.74,.94]+[2,3,8]
 dst=src.copy();dst[:,:,:3]=np.clip(rgb.round(),0,255).astype('u1')
 return tex.encode_gu(dst,fmt,None if is_sky else h['mips'])
def make():
 sky=moonlight()
 arcs=['arc/stage/m33d/'+k+'.arc' for k in ('m33d','a00','a01','a02')]
 allrows=[read(v(k))[1] for k in arcs]
 # Keep DE's external stage keys, but give all private visual textures
 # distinct cache keys and rewrite the matching MRL texture paths.
 names={k:k[:-len(k.split(chr(92))[-1])]+'n'+k.split(chr(92))[-1][1:] for rows in allrows for k,t,d in rows if t==T and k.startswith('stage') and k.split(chr(92))[-1].startswith('m')}
 for path,rows in zip(arcs,allrows):
  out=[];n=0
  for k,t,d in rows:
   if t==T and k in names:
    k1=names[k];d=texture(k,d,sky);k=k1;n+=1
   elif d[:4]==b'MRL\0':
    for key,new in names.items():d=d.replace(key.encode()+b'\0',new.encode()+b'\0')
   elif d[:4]==b'SDL\0' and k.endswith('-f'):d=light(d)
   out.append((k,t,d))
  new=path.replace('m33d','m43d')
  assert new not in vs and new not in gs and n
  print(new,n)
  savearc(new,out)
if __name__=='__main__':make()
