from fields import *
from tower import MOD,TEX,MRL,namehash
import scene,gusdl as gs,mod,collections
from port import arc
from PIL import ImageDraw
gu=Path('scratch/gu/nativeNX/arc/stage/m08d')
def get(d):
 return list(arc((gu/f'a{d:02}.arc').read_bytes()))
def lights(rows):
 return next(b for n,t,b in rows if n.endswith('-f') and t==gs.T_SDL)
def showlight(b):
 s=gs.parse(b)
 return ' '.join(n[:3]+str(np.array(gs.values(s,tr['mColor'])[0])[:3].round(3).tolist()) for i,n,_,tr in gs.objects(s) if ('Light' in n or n=='ColorFog') and 'mColor' in tr)
def mats(rows):
 for n,t,b in rows:
  if t!=MRL:continue
  obj=mod.parse(next(bb for nn,tt,bb in rows if nn==n and tt==MOD))
  lookup={namehash(k):k for k in obj['material_names']}
  _,_,nm,nt,_,to,mo=struct.unpack_from('<4s6I',b)
  paths=[b[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(to,mo,76)]
  for i in range(nm):
   w=struct.unpack_from('<15I',b,mo+i*60)
   block=b[w[13]:w[13]+w[2]]
   if len(block)<128:continue
   tx=struct.unpack_from('<I',block,124)[0]
   yield n,i,lookup.get(w[1],'?'),(paths[tx-1] if tx<=nt and tx else '?'),w,block,b[w[14]:w[14]+w[12]]
def sheet(rows,guonly=True):
 items=[]
 for a,d in rows:
  for k,t,b in d:
   if t!=TEX:continue
   try:im=tex.decode(b) if guonly else cafe_tex(b)
   except:continue
   c=im[:,:,:3].astype(float)
   if ((c[:,:,0]>140)&(c[:,:,0]>c[:,:,1]*1.45)&(c[:,:,1]>c[:,:,2]*1.3)).mean()>.04:
    items.append((a,k,im))
 out=Image.new('RGB',(8*155,((len(items)+7)//8)*112),'#17202d')
 g=ImageDraw.Draw(out)
 for i,(a,k,im) in enumerate(items):
  x=i%8*155;y=i//8*112
  out.paste(Image.fromarray(im[:,:,:3]).resize((150,87)),(x,y))
  g.text((x,y+88),f'{a} '+k.split('/')[-1].replace(f'm05a{a:02}d-t-','').replace(f'm08a{a:02}d-t-','')[-20:],font_size=10)
 out.save('scratch/cv2/'+('gu' if guonly else 'cafe')+'.png')
if __name__=='__main__':
 for a in range(12):
  rows=get(a)
  print(a,len(rows),showlight(lights(rows))[:134],[(i,path.split('/')[-1][-18:]) for n,i,nm,path,w,block,an in mats(rows) if an and nm!='?'][:7],flush=True)
 sheet(((a,get(a)) for a in range(12)))
 sheet(((a,stage(a)) for a in [3,4,5,6,7,8,9,10]),False)
