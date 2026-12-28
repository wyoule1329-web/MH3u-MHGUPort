"""Render the actual v5 meshes at selected poses with a simple software rasterizer."""
from review import *
from PIL import Image,ImageDraw,ImageFont
from gg5 import points,vertices
def pic(pairs,yaw,pitch,w=482,h=264,scale=None,ground=False):
 rot=Rotation.from_euler('yxz',[yaw,pitch,0],degrees=True).as_matrix()
 rot[:,1]*=-1
 for p,_ in pairs:p[:,:3]=p[:,:3]@rot
 g=np.vstack([p[:,:3]for p,_ in pairs]);center=(g.max(0)+g.min(0))/2
 if scale is None:scale=.91*min(np.array([w,h])/np.ptp(g[:,:2],axis=0))
 ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
 paint=ctypes.CDLL('./inspector.so').paint
 dest=np.empty((h,w,3),'u1');dest[:]=[233,233,227]
 if ground:
  center[1]=0;dest[145:]=[211,218,211];dest[145:147]=[106,124,119]
 depth=np.full((h,w),-1e20,'f')
 for p,im in pairs:
  im=np.ascontiguousarray(im);p=np.ascontiguousarray(p,'f')
  p[:,:3]=(p[:,:3]-center)*scale;p[:,:2]+=[w/2,145 if ground else h/2]
  paint(ptr(p),len(p),ptr(im),im.shape[1],im.shape[0],ptr(dest),w,h,ptr(depth))
 return Image.fromarray(dest)
def beast(r,slot,f,rage=False,broken=False,small=False):
 m,im,_=getmm(r,small)
 if not small:
  for x in m['mesh_list']:
   if x['group']==(0 if rage else 16):x['visible']=0
 bank,n=slot
 pose=world(m,r[bank][2],n,[f])[0]
 scale=up('<f',r[322][2],21)[0] if small else 1.
 parts=[]
 for j,p in drawparts(m,pose,broken):
  p[:,:3]*=scale
  parts.append((p,im[j]))
 return parts
def modelpart(r,i):
 mesh=tm.parse(r[373][2]);s=next(z for z in mesh['mesh_list'] if z['group']==i)
 v=np.frombuffer(mesh['vb'],'u1',s['numVertices']*24,24*s['vertexStart']).reshape(-1,24)
 idx=np.array(list(model.strip_triangles(mesh['ib'],s['indexStart'],s['numIndices'])))-s['vertexStart']
 pts=np.column_stack([v[:,:12].copy().view('<f4'),v[:,16:20].copy().view('<f2')])
 pts[:,:3]*=np.array([1.06,.81,1.06])
 return [(pts[idx.flatten()],tex.decode(r[371][2]))]
def main():
 r=read((base/bpath).read_bytes())[1]
 y=read((src/gpath).read_bytes())[1];z=read((base/gpath).read_bytes())[1]
 # Frame with greatest v4 floor penetration in the common attack.
 d=y[5][2];f=up('<I',d,clips(d,'<')[7]+8)[0];m=getmm(y,True)[0]
 worst=int(points(m,vertices(m),d,7,f)[:,1].min(1).argmin())
 def gig(v):return pic(beast(v,(5,7),worst,small=True),73,0,scale=1.42,ground=True)
 got=[
 ('Pale skin','CALM',pic(beast(r,(8,1),36),24,-45)),
 ('Chest markings','UNDERSIDE',pic(beast(r,(8,1),36),-8,52)),
 ('Violet skin','ENRAGED',pic(beast(r,(8,1),36,True),24,-45)),
 ('Broken glands','DAMAGE',pic(beast(r,(8,1),36,broken=True),24,-45)),
 ('Giggi sac','MODEL',pic(modelpart(r,0),42,-14)),
 ('Venom bomb','MODEL',pic(modelpart(r,1),42,-14)),
 ('Giggi in v4','SAME SCALE',gig(y)),
 ('Giggi in v5','SAME SCALE',gig(z)),
 ('Giggi in v5','RESTING',pic(beast(z,(4,1),60,small=True),48,-10))]
 fontdir=Path(os.environ.get('FONTDIR','/usr/share/fonts/truetype/open-sans'))
 def font(n,b='Semibold'):return ImageFont.truetype(str(fontdir/('OpenSans-'+b+'.ttf')),n)
 ink='#152932';light='#f7f6ee';green='#a9d6cc'
 sheet=Image.new('RGB',(1496,1124),ink);canvas=ImageDraw.Draw(sheet)
 canvas.text((27,17),'Gigginox & Giggi',font=font(40,'Bold'),fill=light)
 canvas.text((1470,47),'THE CREEPING VENOM    /    G2    /    V5',anchor='rm',font=font(20,'Bold'),fill=green)
 for j,(name,sub,img)in enumerate(got):
  x=20+(j%3)*487;y=91+(j//3)*326
  sheet.paste(img,(x,y));canvas.rectangle((x,y+264,x+481,y+319),fill=light)
  canvas.text((x+15,y+289),name,font=font(23,'Bold'),fill=ink,anchor='lm')
  canvas.text((x+464,y+291),sub,font=font(15,'Bold'),fill='#2d6059',anchor='rm')
 canvas.text((25,1081),'Offline renders of the mod files. The two attack poses use the same frame and scale. The line marks the local floor.',font=font(20),fill=light)
 sheet.save('Gigginox-v5-models.jpg',quality=94,subsampling=0)
if __name__=='__main__':main()
