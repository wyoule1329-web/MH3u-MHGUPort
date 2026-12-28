"""Optional offline 3D motion review at 60 motion ticks per second.
Requires inspector.so alongside the built Patch/, ffmpeg, and Open Sans.
The sound illustrates selected single cues only. No live AI, VFX or scene."""
from floorcheck import *
from PIL import Image,ImageDraw,ImageFont
import roar,os
W,H=1152,648
fontdir=os.environ.get('FONTDIR','/usr/share/fonts/truetype/open-sans')
def font(n,b='Semibold'):return ImageFont.truetype(fontdir+'/OpenSans-'+b+'.ttf',n)
sheets=[np.ascontiguousarray(tex.decode(rr[i][2])).copy() for i in (3,0)]
for im in sheets:im[:,:,3]=255
icon=tex.decode((ROOT/'mhgu_de/micon_sd.tex').read_bytes())[360:432,432:504]
ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
paint=ctypes.CDLL('./inspector.so').paint
def project(ms,rot):
 for mat in ms:
  pts=[[],[]]
  for k,x,u,ix in parts(mat):
   pts[k].append(np.column_stack((x@rot,u))[ix])
  yield [np.concatenate(r).astype('f') for r in pts]
def backdrop(idx,title):
 y,x=np.mgrid[:H,:W]
 b=np.clip(((x-W*.5)/W)**2+((y-H*.34)/H)**2,0,1)
 c=np.array([252,251,246])-b[:,:,None]*np.array([47,39,23])
 base=Image.fromarray(c.astype('u1'))
 ctx=ImageDraw.Draw(base)
 ink='#182f39';aqua='#287269'
 ctx.rectangle((0,0,W,98),ink)
 ctx.line((0,98,W,98),fill='#a28b56',width=3)
 ctx.text((124,12),'GIGGINOX',font=font(37,'Bold'),fill='#fffcf1')
 ctx.text((125,60),'G2    /    THE CREEPING VENOM',font=font(16,'Bold'),fill='#a9d5cb')
 ctx.text((W-40,48),title,anchor='rm',font=font(32,'Semibold'),fill='#fffcf1')
 ctx.line((34,587,W-34,587),fill='#afb9b4',width=1)
 ctx.text((36,605),'MH3U   /   MHGU      •      MODEL PREVIEW      /      V2',font=font(16,'Bold'),fill=aqua)
 ctx.text((W-37,605),f'0{idx}   /   05',anchor='ra',font=font(16,'Bold'),fill=ink)
 bg=np.array(base)
 alpha=icon[:,:,3:4].astype(float)/255
 bg[13:85,31:103]=icon[:,:,:3]*alpha+bg[13:85,31:103]*(1-alpha)
 return bg
def render(num,title,seq,angle):
 ms=np.concatenate([matrices(bank,j,np.arange(0,end,2))for bank,j,end in seq])
 rot=Rotation.from_euler('yxz',[angle,5,0],degrees=True).as_matrix()
 rot[:,1]*=-1
 data=list(project(ms,rot))
 bounds=np.stack([(p[:,:3].min(0),p[:,:3].max(0))for d in data for p in d])
 lo,hi=bounds[:,0].min(0),bounds[:,1].max(0)
 scale=min(1020/(hi[0]-lo[0]),445/(hi[1]-lo[1]))
 offset=np.array([W*.5,344])-.5*(lo+hi)[:2]*scale
 bg=backdrop(num,title)
 shadowy=min(558,int(offset[1]+22))
 X=np.arange(W)[None,:];Y=np.arange(H)[:,None]
 for step,shapes in enumerate(data):
  dest=bg.copy()
  dep=np.full((H,W),-1e20,'f')
  a=shapes[0]
  mid=offset[0]+scale*(a[:,0].min()+a[:,0].max())/2
  spread=np.ptp(a[:,0])*scale*.38
  strength=.19*np.clip(1-1.6*(hi[1]-a[:,1].max())/(hi[1]-lo[1]),.23,1)
  sh=slice(shadowy-38,shadowy+37)
  mask=strength*np.exp(-((X-mid)/spread)**2-((Y[sh]-shadowy)/12)**2)
  dest[sh]=dest[sh]*(1-mask[:,:,None])
  for p,im in zip(shapes,sheets):
   p[:,:3]*=scale;p[:,:2]+=offset
   h,w=im.shape[:2]
   paint(ptr(p),len(p),ptr(im),w,h,ptr(dest),W,H,ptr(dep))
  dest[585:589,34:34+int((W-68)*(step+1)/len(data))]=[40,114,105]
  yield dest
jobs=[
 ('Roar',[(0,36,343)],49,[(58,'vo_bind',.63)]),
 ('Leaping body press',[(2,74,183)],62,[(52,'vo_atk_new02',.61),(64,'se_landing',.46)]),
 ('Poison spit',[(2,43,203)],46,[(92,'vo_breath_atk',.53),(96,'vf_shell_atk',.31)]),
 ('Backward leap',[(2,64,211)],55,[(74,'vo_breath_atk',.49),(116,'se_landing',.39)]),
 ('Poison gas',[(2,12,192),(2,13,101)],43,[(88,'vo_atk_new01',.65),(114,'vf_arc',.31)])]
frames=sum((n+1)//2 for _,seq,_,_ in jobs for b,i,n in seq)
def main():
 aud=np.zeros(frames*1600)
 start=0
 for title,seq,ang,cues in jobs:
  for t,key,weight in cues:
   a=roar.pcm(next(d for k,_,d in rr[16:59]if k.endswith('_'+key)))
   pos=start+800*t
   seg=aud[pos:pos+len(a)]
   seg+=weight*a[:len(seg)]
  start+=sum((n+1)//2*1600 for b,j,n in seq)
 roar.save('demo.wav',np.clip(aud,-32768,32767))
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','-','-i','demo.wav','-vcodec','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','Gigginox-v2-preview.mp4']
 enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for j,(title,seq,angle,_) in enumerate(jobs):
  print(title,flush=True)
  for step,img in enumerate(render(j+1,title,seq,angle)):
   if step==[65,23,48,49,61][j]:output('clip%d.ppm'%j,img)
   enc.stdin.write(img.tobytes())
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':main()
