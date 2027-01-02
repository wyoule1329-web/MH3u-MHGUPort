from files import *
import compare,sys
from PIL import Image,ImageDraw
c=[((-520,300,-20),55,-.25),((-460,410,20),71,-.44),((-890,290,160),18,.33),((-490,350,-34),92,-.19),((-590,286,50),270,.01)]
v=[((3100,260,-1330),78,-.15),((350,310,-5030),181,-.21),((400,310,-4260),230,-.25),((0,315,-410),345,-.215)]
def shots(a,key,vs):
 out=Image.new('RGB',(900,len(vs)*237))
 for j,raw in enumerate([zipfile.ZipFile('CoastalVolcanoV2.zip').read(ROOT+NX+f'arc/stage/m42d/a{a:02}.arc'),Path(f'scratch/cv3/test/a{a:02}.arc').read_bytes()]):
  m=compare.load(a,raw)
  for i,(p,yaw,pi) in enumerate(vs):out.paste(compare.render(m,p,yaw,pi,(450,237)),(450*j,i*237))
 out.save('scratch/cv3/'+key+'.png')
if __name__=='__main__':
 shots(0,'near',c);shots(7,'ground',v)
