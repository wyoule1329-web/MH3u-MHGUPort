"""Optional offline 3D motion review at 60 motion ticks per second.
Requires inspector.so alongside the built Patch/, ffmpeg, and Open Sans.
The sound illustrates selected single cues only. No live AI, VFX or scene."""
"""Approximate effect placement in the optional model review.
No game logic or hit testing. Timings are read from the private archive."""
from props import *
from pellet import records
import math
sprites=tex.decode(rr[283][2]).copy()
placed={q:np.array(up('<3f',r)) for j,k,q,b,p,r in records(rr[399][2]) if j==1}
def extras(n,f,rot):
 if n not in [4,5]:return []
 s=12 if n==4 else 3
 objects=[]
 for a,b,rid in stages[s]:
  if not (a<=f<b):continue
  if rid not in (330,331,332):continue
  if rid==332:
   for j,ang in [(2,0.),(3,1.12),(2,-1.12)]:
    birth=f-a;dist=(1-.992**birth)/.008
    p=asset(j)
    p[:,:3]=p[:,:3]@Rotation.from_euler('y',ang).as_matrix().T
    p[:,:3]+=placed[332]+[math.sin(ang)*17.0*dist,0.,math.cos(ang)*17.0*dist]
    p[:,:3]=p[:,:3]@rot;objects.append(p)
  else:
   p=asset(0 if rid==330 else 1);p[:,:3]=(p[:,:3]+placed[rid])@rot
   objects.append(p)
 return objects
def gas(dest,n,f,rot,scale,offset):
 if n not in (4,5):return
 t=f-(114 if n==4 else 170)
 if t<0 or t>57:return
 radius=5 if n==4 else 8
 for j in range(radius):
  dt=t-j%3*5
  if not 0<=dt<42:continue
  angle=j*6.283/radius
  origin=placed[332] if n==4 else placed[331]
  pos=origin+np.array([dt*6.8*math.cos(angle),47+2.7*dt,dt*6.8*math.sin(angle)])
  center=((pos@rot)[:2]*scale+offset).astype(int)
  sz=int(scale*(90+2*dt));q=np.arange(-sz,sz)
  ax=np.minimum(127,((q+sz)/max(1,sz)*64).astype(int))
  d=sprites[ax[:,None]+(j%2)*128,ax[None,:]+((j//2)%2)*128,3]
  tx,ty=center
  if tx<sz or ty<sz+102 or tx+sz>=W or ty+sz>=580:continue
  a=d[:,:,None]/255.*min(1.,dt/4,(42-dt)/19)*(.55 if n==5 else .22)
  z=dest[ty-sz:ty+sz,tx-sz:tx+sz]
  z[:]=np.clip(z*(1-a)+np.array([157,72,180])*a,0,255)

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
 ctx.text((36,605),'MH3U   /   MHGU      •      OFFLINE MODEL PREVIEW      /      V3',font=font(16,'Bold'),fill=aqua)
 ctx.text((W-37,605),f'0{idx}   /   05',anchor='ra',font=font(16,'Bold'),fill=ink)
 bg=np.array(base)
 alpha=icon[:,:,3:4].astype(float)/255
 bg[13:85,31:103]=icon[:,:,:3]*alpha+bg[13:85,31:103]*(1-alpha)
 return bg
def render(num,title,seq,angle):
 ms=np.concatenate([matrices(bank,j,np.arange(0,end,2))for bank,j,end in seq])
 rot=Rotation.from_euler('yxz',[angle,{3:-9,4:-21,5:-14}.get(num,5),0],degrees=True).as_matrix()
 rot[:,1]*=-1
 data=list(project(ms,rot))
 bounds=np.stack([(p[:,:3].min(0),p[:,:3].max(0))for d in data for p in d])
 lo,hi=bounds[:,0].min(0),bounds[:,1].max(0)
 if num in (4,5):
  props=np.concatenate([p[:,:3] for frame in range(0,len(data)*2,2) for p in extras(num,frame,rot)])
  lo=np.minimum(lo,props.min(0));hi=np.maximum(hi,props.max(0))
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
  if num==3:
   dest[sh]=bg[sh]
  shapes=shapes+extras(num,step*2,rot)
  textures=[night if num in (2,5) else mother,nodules]+[atlas]*(len(shapes)-2)
  for p,im in zip(shapes,textures):
   p[:,:3]*=scale;p[:,:2]+=offset
   h,w=im.shape[:2]
   paint(ptr(p),len(p),ptr(im),w,h,ptr(dest),W,H,ptr(dep))
  gas(dest,num,step*2,rot,scale,offset)
  dest[585:589,34:34+int((W-68)*(step+1)/len(data))]=[40,114,105]
  yield dest
jobs=[
 ('Normal',[(0,1,170)],49,[]),
 ('Enraged',[(0,36,342)],49,[(58,'vo_bind',.57)]),
 ('Travel flight',[(1,2,226)],12,[(58,'se_wing',.28),(138,'se_wing',.28),(209,'se_wing',.28)]),
 ('Giggi sac',[(2,12,274)],-40,[(58,'vo_atk_new01',.46),(73,'vf_save_elec',.37)]),
 ('Poison bomb',[(2,3,336)],65,[(116,'vo_atk_new01',.45),(170,'vf_arc',.41)])]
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
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','-','-i','demo.wav','-vcodec','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','Gigginox-v3-preview.mp4']
 enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for j,(title,seq,angle,_) in enumerate(jobs):
  print(title,flush=True)
  for step,img in enumerate(render(j+1,title,seq,angle)):
   if step in [[26],[65],[31],[42,76],[78,99]][j]:output('clip%d-%d.ppm'%(j,step),img)
   enc.stdin.write(img.tobytes())
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':main()
