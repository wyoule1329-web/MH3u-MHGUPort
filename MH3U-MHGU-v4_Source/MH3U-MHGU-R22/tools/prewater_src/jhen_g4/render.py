from dragon import *
from actor import ROOT
from qc import *
from PIL import Image
def picture(angle=65,sz=900,pose=(41,1),tilt=-8,old=False,sand=True,groups=(8,9,10,12)):
 r=read(((P('..')if old else P('.'))/ROOT/JARC).read_bytes())[1]
 m=tm.parse(r[33][2])
 layers=[np.array(Image.fromarray(tex.decode(r[idx][2])).resize((1024,1024))) for idx in (0,7,13)]
 for layer in layers[:2]:layer[:,:,3]=255
 m['mesh_list']=[z for z in m['mesh_list'] if z['material'] in ((0,2,5) if sand else (0,2)) and z['group'] in (0,1,2,3,4,5,102,*groups)]
 return render(m,np.stack(layers),angle=angle,sz=sz,tilt=tilt,**({} if pose is None else dict(bank=r[pose[0]][2],slot=pose[1])))
if __name__=='__main__':
 output('look.ppm',np.vstack([picture(angle=68,sz=1280,tilt=-12)[369:911],picture(angle=50,tilt=-48,sz=1280)[258:1022]]))
