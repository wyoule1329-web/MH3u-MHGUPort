from fields import *
import compare,sys
from PIL import ImageDraw
def views(a):
 if a==8:return [((3220,400,1350),195,-.36),((2450,270,2140),178,-.55),((3200,300,600),40,.04),((-1600,405,1200),13,.07),((150,400,1900),165,-.42),((1150,370,875),110,-.04)]
 if a==7:return [((600,350,-6880),90,-.11),((265,325,-6220),205,-.12),((3100,260,-1330),78,-.15),((-2114,275,268),315,-.14),((2300,300,1170),92,-.07),((0,280,0),150,-.16)]
 if a==9:return [((-1200,330,-1620),147,.05),((325,280,-60),90,.06),((600,320,229),24,-.12),((800,315,859),165,-.075),((-760,390,880),220,-.1),((500,280,-940),78,-.22)]
 out=[]
 for u,d,_,_,_,to,yaw in paths(ELF.read_bytes()):
  if d==a:
   x,y,z=to;out.extend([((x,y+275,z),v,-.10) for v in [yaw*360/65536,180-yaw*360/65536]])
 return out[:6]
def report(a,b):
 ms=compare.load(a,b)
 im=Image.new('RGB',(1100,3*307))
 for j,(eye,yaw,pitch) in enumerate(views(a)):
  r=compare.render(ms,eye,yaw,pitch,(550,307))
  ImageDraw.Draw(r).text((8,9),str(j),fill='white',font_size=18)
  im.paste(r,(550*(j%2),307*(j//2)))
 return im
if __name__=='__main__':
 for a in map(int,sys.argv[2:]):
  if sys.argv[1]=='v1':b=zipfile.ZipFile('CoastalVolcanoV1.zip').read(ROOT+NX+f'arc/stage/m42d/a{a:02}.arc')
  else:b=Path(f'scratch/cv2/test/a{a:02}.arc').read_bytes()
  report(a,b).save(f'scratch/cv2/{sys.argv[1]}-{a}.png')
