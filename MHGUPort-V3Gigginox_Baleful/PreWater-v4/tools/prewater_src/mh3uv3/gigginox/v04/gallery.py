"""Illustrate selected poses directly from the built archives. No gameplay capture."""
from review import *
from PIL import Image,ImageDraw,ImageFont
fontdir=Path(os.environ.get('FONTDIR','/usr/share/fonts/truetype/open-sans'))
def font(n,b='Semibold'):return ImageFont.truetype(str(fontdir/('OpenSans-'+b+'.ttf')),n)
ink='#112b32';green='#9adeb9';light='#f7f5ec';mint='#116e6d'
def main():
 R=read((base/bpath).read_bytes())[1];Z=read((base/gpath).read_bytes())[1]
 A=getmm(R);B=getmm(Z,True)
 shots=[
 ('Calm',8,1,36,42,-12),('Enraged',8,1,36,42,-12),('Broken parts',8,1,36,42,-12),
 ('Giggi sac',10,12,88,-85,-16),('Hatching',10,12,159,25,-24),('Poison bomb',10,28,117,-122,-20),
 ('Giggi  /  Resting',4,1,64,54,-16),('Giggi  /  Alert',4,2,61,54,-16),('Giggi  /  Attack',5,2,85,54,-16)]
 sheet=Image.new('RGB',(1488,1074),ink);ctx=ImageDraw.Draw(sheet)
 ctx.text((35,20),'Gigginox & Giggi',font=font(40,'Bold'),fill=light)
 ctx.text((1450,51),'G2    /    THE CREEPING VENOM      •      V4',font=font(20,'Bold'),fill=green,anchor='rm')
 for j,(title,b,s,f,a,y)in enumerate(shots):
  gig=j>=6
  img=sampleview(Z if gig else R,B if gig else A,b,s,f,[a,y,0],478,247,broken=j==2,rage=j==1,gig=gig)
  px,py=21+483*(j%3),98+303*(j//3)
  sheet.paste(Image.fromarray(img),(px,py))
  ctx.rectangle((px,py+246,px+477,py+297),fill=light)
  ctx.text((px+17,py+270),title,anchor='lm',font=font(20,'Bold'),fill=ink)
  ctx.text((px+460,py+270),f'FRAME {f:03}',anchor='rm',font=font(14,'Bold'),fill=mint)
 ctx.text((28,1037),'Offline model renders   /   Poses and states selected for comparison. Giggi shown enlarged.',anchor='lm',font=font(20),fill=light)
 sheet.save('Gigginox-v4-models.jpg',quality=94,subsampling=0)
if __name__=='__main__':main()
