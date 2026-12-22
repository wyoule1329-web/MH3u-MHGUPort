from files import *
import compare,sys
from PIL import ImageDraw
def shots(m,src,poses):
 out=Image.new('RGB',(1080,4*195))
 for i,(x,y,z,yaw,pi) in enumerate(poses):
  im=compare.render(m,(x,y,z),yaw,pi,(360,195))
  ImageDraw.Draw(im).text((5,5),str(yaw),font_size=14)
  out.paste(im,(360*(i%3),195*(i//3)))
 out.save('scratch/cv3/'+src+'.png')
if __name__=='__main__':
 for key in sys.argv[1:]:
  b=zipfile.ZipFile('CoastalVolcanoV2.zip').read(ROOT+NX+'arc/stage/m42d/a00.arc') if key=='v2' else Path('scratch/cv3/test/a00.arc').read_bytes()
  m=compare.load(0,b)
  shots(m,key,[(-590,265,100,angle,.04) for angle in range(0,360,30)])
