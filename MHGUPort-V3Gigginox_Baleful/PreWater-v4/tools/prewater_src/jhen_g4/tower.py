"""Tower 3. Reuse the port's cloud bank, MHGU's painted cloud details
and the stock night moon. Maintain the two original spherical UVs."""
from actor import savearc,ROOT,T,tex
from mod import read,v
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image,ImageDraw,ImageFont
areas=['arc/stage/m39d/a0%d.arc'%i for i in range(2)]
def get(path,i):
 k,t,d=read(v(path))[1][i];assert t==T
 return tex.decode(d).astype('f')
def ramp(x):
 z=np.clip(x,0,1)
 return z*z*(3-2*z)
def sample(a,x,y):
 return map_coordinates(a,[y,x],order=1,mode='reflect')
def paint(old):
 a=tex.decode(old).astype('f')
 h,w=a.shape[:2];assert (w,h)==(2048,1024)
 clouds=get(areas[1],1)[:62,:,:3]
 detail=get('arc/stage/m34d/a01.arc',7)[:,:,0]
 moon=get('arc/stage/m32d/a01.arc',16)
 y,x=np.indices((h,w),dtype='f')+.5
 u=x/w;v=y/h;az=(u-.5)*2*np.pi
 rgb=np.zeros((h,w,3),dtype='f')+[6,11,37]
 rgb+=ramp((v-.065)/.44)[...,None]*[22,50,95]
 rgb+=np.exp(-((v-.49)/.10)**2)[...,None]*[22,19,14]
 # Light source at 28 degrees. Project onto the sphere, including
 # longitude compression and angular separation from the light.
 elev=(.5-v)*np.pi;theta=.157*np.pi
 l=np.cos(elev)*np.sin(az)
 t=np.cos(theta)*np.sin(elev)-np.sin(theta)*np.cos(elev)*np.cos(az)
 z=np.sin(theta)*np.sin(elev)+np.cos(theta)*np.cos(elev)*np.cos(az)
 fall=np.maximum(0,2-2*z)
 rgb+=np.exp(-fall/.207)[...,None]*[25,39,50]+np.exp(-fall/.030)[...,None]*[56,70,73]
 # Thin out the original starfield, removing the photographed moon,
 # atmospheric band, mirrored lower pole and meridian seam.
 src=a[:,:,:3].mean(2)
 dots=np.clip((src-gaussian_filter(src,1.6)-22)*1.3,0,146)
 dots*=ramp((.421-v)*11)*ramp((v-.02)*9)*ramp(np.minimum(x,w-x)/8)
 rgb+=dots[...,None]*[.78,.87,1.]
 mx=31.5+209*l;my=31.5-209*t
 def disc(channel):return map_coordinates(moon[:,:,channel],[my,mx],order=1,mode='constant')
 alpha=ramp(disc(3)/92)*(z>0)
 disk=disc(1)[...,None]*[.53,.535,.49]+[102,113,140]
 rgb=rgb*(1-alpha[...,None])+disk*alpha[...,None]
 # Two continuous banks with different scale and phase. Use the same
 # horizon pigments as the m13a01n distant scenery used by this area.
 for i in range(2):
  off=.014*np.sin(3*az+.5+i*4)+.006*np.cos(6*az+1.8*i)+.003*np.sin(10*az-i)
  layer=(v+off-(.21 if not i else .327))/(.25 if not i else .186)
  cx=(u*(4 if not i else 6)+.053*np.sin(5*az+2*i)+.35*i)*128-.5
  cy=layer*61
  depth=sample(clouds[:,:,1],cx,cy)
  dx=(u*4+.11*np.sin(6*az)+.84*i)*256-.5;dy=(v+off*.25)*932-188
  noise=sample(detail,dx,dy)/255
  mask=ramp(layer*3.3)*ramp((1-layer)*3.7)
  amount=ramp((depth-24)/59+.49*(noise-.56))
  lit=np.exp(-fall/.23)*.62+.14
  if i==0:
   weight=(mask*amount*.53)[...,None]
   cloud=[47,83,156]+(lit*noise)[...,None]*[72,77,89]
  else:
   weight=(mask*ramp((depth-22)/35+.6*(noise-.5))*.92)[...,None]
   cloud=[8,17,54]+(amount*.83+noise*.3)[...,None]*[27,57,85]+(lit*(amount**2))[...,None]*[85,91,97]
  rgb=rgb*(1-weight)+weight*cloud
 haze=ramp((v-.404)/.116)[...,None]
 rgb=rgb*(1-haze)+haze*[38,63,114]
 rgb+=ramp((v-.53)/.18)[...,None]*[-24,-39,-59]
 out=a.astype('u1')
 out[:,:,:3]=np.clip(rgb+.5,0,255).astype('u1')
 hd=tex.parse(old)
 assert hd['mips']==12 and hd['fmt']==19
 fresh=tex.encode_gu(out,'bc1',12)
 assert len(old)==len(fresh)
 return old[:68]+fresh[68:]
def make():
 sky=None
 for file in areas:
  rows=read(v(file))[1];k,t,old=rows[0]
  assert t==T and k.endswith('TowerNight_BM')
  if sky is None:sky=paint(old);orig=old
  assert old==orig
  savearc(file,[(k,t,sky),*rows[1:]])
  print(file,k,tex.parse(sky)['mips'],'mips')
def projection(b):
 a=tex.decode(b).astype('f')
 y,x=np.indices((420,960),dtype='f')+.5
 # 100 degree horizontal camera, angled up 23 degrees
 f=480/np.tan(np.deg2rad(50));yaw=(x-480)/f;pitch=(210-y)/f
 el=np.deg2rad(23)
 dep=np.cos(el)-pitch*np.sin(el)
 lat=np.arctan2(pitch*np.cos(el)+np.sin(el),np.sqrt(yaw**2+dep**2))
 lon=np.arctan2(yaw,dep)
 return Image.fromarray(np.stack([sample(a[:,:,i],1023.5+lon*1024/np.pi,511.5-lat*1024/np.pi) for i in range(3)],2).astype('u1'))
def proof():
 canvas=Image.new('RGB',(960,928),'#0e1422');pen=ImageDraw.Draw(canvas)
 font=ImageFont.truetype('DejaVuSans.ttf',18)
 for i,(title,readarc) in enumerate([('V4    /    Tower 3',v),('V5    /    Tower 3',lambda p:(ROOT/p).read_bytes())]):
  pen.text((18,464*i+10),title,fill='#e0e9f9',font=font)
  pen.text((940,464*i+10),'Sky texture preview',anchor='ra',fill='#a8bcd4',font=font)
  canvas.paste(projection(read(readarc(areas[1]))[1][0][2]),(0,464*i+44))
 canvas.save('Tower-3-sky.png')
if __name__=='__main__':make()
