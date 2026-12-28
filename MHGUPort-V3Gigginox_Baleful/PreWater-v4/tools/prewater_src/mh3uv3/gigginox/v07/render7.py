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
def render(r,b,slot,t,yaw,angle,bit=1,broken=False,w=550,h=322):
 m,im,_=getmm(r)
 for x in m['mesh_list']:
  if x['group'] in (0,16):x['visible']&=int((bit&(1<<x['group']))>0)
 pose=world(m,r[8+b][2],slot,[t])[0]
 return pic([(p,im[k]) for k,p in drawparts(m,pose,broken)],yaw,angle,w,h)
def preview(old,rows,states,out):
 fontdir=Path(os.environ.get('FONTDIR','/usr/share/fonts/truetype/open-sans'))
 def font(n,b='Semibold'):return ImageFont.truetype(str(fontdir/('OpenSans-'+b+'.ttf')),n)
 ink='#182d36';light='#f8f7f1';green='#a9d6cc'
 sheet=Image.new('RGB',(1552,875),ink);canvas=ImageDraw.Draw(sheet)
 canvas.text((25,14),'Gigginox  /  MH3U skins',font=font(39,'Bold'),fill=light)
 canvas.text((1526,46),'THE CREEPING VENOM    /    G2    /    V7',anchor='rm',font=font(19,'Bold'),fill=green)
 a,b,c=states[0],states[1],states[3]
 assert a==c==1 and b==65536
 shots=[
 ('Previous skin','V6',old,a,(0,1,36,154,57)),
 ('Normal','V7',rows,a,(0,1,36,154,57)),
 ('Enraged','V7',rows,b,(0,1,36,154,57)),
 ('Back clutch','NORMAL',rows,a,(2,12,118,85,10)),
 ('Venom bomb','ENRAGED',rows,b,(2,37,109,-105,18)),
 ('After rage ends','NORMAL',rows,c,(0,1,36,46,-31))]
 for j,(label,tag,r,bit,args)in enumerate(shots):
  view=render(r,*args,bit=bit,w=1491,h=825).resize((497,275),Image.Resampling.LANCZOS)
  x=22+j%3*505;y=91+j//3*344
  sheet.paste(view,(x,y))
  canvas.rectangle((x,y+275,x+496,y+334),fill=light)
  canvas.text((x+14,y+303),label,anchor='lm',font=font(22,'Bold'),fill=ink)
  canvas.text((x+482,y+303),tag,anchor='rm',font=font(16,'Bold'),fill='#31655f')
 canvas.text((24,795),'Offline renders of the packaged models. The top row uses the same pose and camera angle for all three skins.',font=font(21),fill=light)
 canvas.text((24,830),'The mod selects the skin at each change of rage state. In-game lighting and timing still need a Suyu test.',font=font(19),fill=green)
 sheet.save(out/'Gigginox-v7-skins.jpg',quality=94,subsampling=0)
