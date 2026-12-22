"""Offline QC sheet from the two published overlays, using the actual packaged diffuse maps."""
from ivory_release import *
from model_sheet import render,ImageDraw,ImageFont
def guide(root):
 files=readback(root)
 im=Image.new('RGB',(1440,1340),'#f6f2e8')
 dr=ImageDraw.Draw(im)
 def label(x,y,txt,sz,color='#142e3b',font='SansCondensed-Bold',anchor='la'):
  face=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+font+'.ttf',sz)
  dr.text((x,y),txt,font=face,fill=color,anchor=anchor)
 dr.rectangle((0,0,1440,161),fill='#102d3d')
 label(50,22,'NO SWIM    /    MH3U  ×  MHGU',20,'#ffd281','SansMono-Bold')
 label(1389,22,'SMITHY    /    11 WEAPON LINES',20,'#ffd281','SansMono-Bold','ra')
 label(47,55,'Ivory Lagiacrus',62,'#fff9ed','Serif-Bold')
 types={0:'Great Sword',1:'Sword & Shield',2:'Hammer',3:'Lance',4:'Heavy Bowgun',6:'Light Bowgun',7:'Long Sword',8:'Switch Axe',9:'Gunlance',10:'Bow',11:'Dual Blades'}
 for order,k in enumerate([11,0,1,2,3,7,8,9,4,6,10]):
  slot=order+1 if order else 0
  x=50+slot%3*453;y=196+slot//3*264
  cid,old,i,num=refs()[k]
  w=886 if k==11 else 433
  dr.line((x,y,x+w,y),fill='#aaa897',width=2)
  label(x,y+10,'%02d   %s'%(order+1,types[k].upper()),17,'#8f4826','SansMono-Bold')
  raw=files[path(k,target(k))]
  if k==11:label(x+883,y+10,'LEFT  /  RIGHT',17,'#8f4826','SansMono-Bold','ra')
  for j in range(2 if k==11 else 1):
   component=raw
   if k==11:
    hand='lr'[j]
    component=pack([(n,t,b)for n,t,b in arc(raw) if t!=MOD or n.endswith(f'sou_{hand}030')])
   part=render(component,1299,438).resize((433,146),Image.Resampling.LANCZOS)
   im.paste(part,(x+453*j,y+37),part)
  label(x,y+181,strings()[k,i],29)
  upgrades='  →  '.join(strings()[k,ix] for ix in range(i+1,i+num))
  label(x,y+218,upgrades,19,'#3b595f','Sans')
 dr.line((50,1258,1390,1258),fill='#aaa897',width=2)
 label(50,1280,'Offline views of the main models at rest. In-game lighting, attachments and poses may differ.',21,'#3b595f','Sans')
 fn=root/'NoSwim-Ivory-Guide.jpg'
 im.save(fn,quality=94,optimize=True);fn.chmod(0o644)
 im.thumbnail((880,858));im.save('/dev/shm/ivory-guide.png')
if __name__=='__main__':guide(Path(sys.argv[1])if len(sys.argv)>1 else Path.cwd())
