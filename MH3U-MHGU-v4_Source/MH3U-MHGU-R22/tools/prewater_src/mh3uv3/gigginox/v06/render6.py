from review import *
from PIL import Image,ImageDraw,ImageFont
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
def preview(r,out):
 m,im,_=getmm(r)
 fontdir=Path(os.environ.get('FONTDIR','/usr/share/fonts/truetype/open-sans'))
 def font(n,b='Semibold'):return ImageFont.truetype(str(fontdir/('OpenSans-'+b+'.ttf')),n)
 ink='#152932';light='#f7f6ee';green='#a9d6cc'
 sheet=Image.new('RGB',(1570,878),ink);canvas=ImageDraw.Draw(sheet)
 canvas.text((27,13),'Gigginox  /  Sac attacks',font=font(38,'Bold'),fill=light)
 canvas.text((1542,43),'THE CREEPING VENOM     /     G2     /     V6',anchor='rm',font=font(20,'Bold'),fill=green)
 cases=[('Tail curls over the clutch',2,12,74,85,12),('Sac on the back',2,12,118,82,10),
        ('Three larvae emerge',2,12,149,65,21),('Second laying motion',4,1,152,-105,23),
        ('Ground bomb',2,28,116,91,11),('Second venom attack',2,37,112,-104,15)]
 for j,(title,b,s,f,yaw,pitch) in enumerate(cases):
  rage=j in (3,5)
  for i,x in enumerate(m['mesh_list']):
   if x['group'] in (0,16) and i not in (26,27):
    x['visible']=int(x['group']==(16 if rage else 0))
  pose=world(m,r[8+b][2],s,[f])[0]
  mesh=list(drawparts(m,pose,j==5))
  # Determine visible pixels with identical depth testing, using the unused
  # skin region as a second ID buffer. The image itself uses the original maps.
  def raster(mask=False):
   pairs=[]
   for k,p in mesh:
    q=im[k]
    if mask:
     q=np.zeros_like(q);q[:,:,3]=255
     if k in (0,1):q[816:1008,640:832,:3]=[0,255,0]
    pairs.append((p.copy(),q))
   return pic(pairs,yaw,pitch,1512,825)
  pixels=(np.asarray(raster(True))[:,:,1]==255).sum()
  assert pixels>300
  print('PASS motion %d/%d, frame %d. %d visible attack pixels at 1512 x 825 in the software depth check.'%(b,s,f,pixels))
  shot=raster().resize((504,275),Image.Resampling.LANCZOS)
  x,y=22+j%3*511,84+j//3*344
  sheet.paste(shot,(x,y))
  canvas.rectangle((x,y+275,x+503,y+336),fill=light)
  canvas.text((x+14,y+303),title,font=font(21,'Bold'),anchor='lm',fill=ink)
  canvas.text((x+489,y+304),'%d/%d    ·    F%d'%(b,s,f),font=font(16,'Bold'),anchor='rm',fill='#2d6059')
 canvas.text((25,790),'Offline renders of the packaged model and motion data. Each label shows the motion and frame.',font=font(21),fill=light)
 canvas.text((25,828),'The three emerging larvae are visual. Fightable Giggi still come from the area spawns.',font=font(19),fill=green)
 sheet.save(out/'Gigginox-v6-sacs.jpg',quality=94,subsampling=0)
