"""Fixed-camera inspection of the actual released GU meshes with a simple unlit shader."""
from pathlib import Path
import numpy as np
import io,base64,sys,struct,zipfile,mod,tex,port
from tower import MRL,MOD,TEX
from fields import DISPLAY
import moderngl as gl
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
ctx.enable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
ctx.front_face='ccw';ctx.depth_func='<='
ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
pr=ctx.program(vertex_shader='''#version 330
uniform mat4 m;
in vec3 x;
in vec2 t;
in vec4 c;
out vec2 uv;
out vec4 clr;
void main(){
gl_Position=m*vec4(x,1.);
uv=t;clr=c;
}''',fragment_shader='''#version 330
in vec2 uv;
in vec4 clr;
uniform sampler2D img;
uniform float blend;
uniform float gain;
uniform float threshold;
out vec4 rgb;
void main(){
vec4 a=texture(img,uv);
rgb=vec4(a.rgb*clr.rgb*gain,mix(1.,a.a*clr.a,blend));
if(rgb.a<threshold) discard;
}''')
def load(a,raw,step=0,key=None,origin=None):
 rows=list(port.arc(raw)); meshes=[]
 k=key or f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
 g=mod.parse(next(b for n,t,b in rows if n==k and t==MOD))
 lib=next(b for n,t,b in rows if n==k and t==MRL)
 magic,ver,nm,nt,_,to,mo=struct.unpack_from('<4s6I',lib)
 images={}
 v=np.frombuffer(g['vb'],'u1').reshape(-1,24)
 for mesh in g['mesh_list']:
  name=g['material_names'][mesh['material']]
  w=struct.unpack_from('<15I',lib,mo+60*mesh['material'])
  j=struct.unpack_from('<I',lib,w[13]+(88 if w[2]==608 else 124))[0]-1
  path=lib[to+76*j+12:to+76*j+76].split(b'\0')[0].decode().replace(chr(92),'/')
  if path not in images:
   rgb=tex.decode(next(b for n,t,b in rows if n==path and t==TEX))
   texture=ctx.texture(rgb.shape[1::-1],4,rgb.copy().tobytes());texture.build_mipmaps()
   images[path]=texture
  idx=np.frombuffer(g['ib'],'<u2')[mesh['indexStart']:][:mesh['numIndices']+1].reshape(-1,4)[:,:3].ravel()
  p=v[idx,:12].copy().view('<f4');uv=v[idx,16:20].copy().view('<f2');col=v[idx,20:].copy()/255
  if origin is not None:p+=np.asarray(origin)
  if step and a==6 and w[12]==92:
   an=lib[w[14]:w[14]+w[12]]
   duration=struct.unpack_from('<I',an,8)[0];end=struct.unpack_from('<I',an,68)[0]
   delta=np.array(struct.unpack_from('<ff',an,72))
   uv=uv.astype(float)+delta*min((step%duration)/end,1.)
  buff=ctx.buffer(np.concatenate([p,uv,col],axis=1).astype('f4').tobytes())
  vao=ctx.vertex_array(pr,[(buff,'3f 2f 4f','x','t','c')])
  meshes.append((mesh['alpha'],images[path],vao,p.mean(0),name,path,w))
 return meshes
def render(ms,pos,yaw,pitch,sz=(960,540),ortho=None,mode=0,gain=2.55):
 w,h=sz
 fb=ctx.simple_framebuffer(sz);fb.use()
 pos=np.array(pos,float)
 fb.clear(1.,0,1.,1)
 d=np.deg2rad(yaw)
 f=np.array([np.sin(d),pitch,-np.cos(d)])
 f/=np.linalg.norm(f)
 right=np.cross(f,[0,1,0]);right/=np.linalg.norm(right)
 mat=np.eye(4)
 mat[:3,:3]=[right,np.cross(right,f),-f]
 mat[:3,3]=-mat[:3,:3]@pos
 proj=np.array([[1.20,0,0,0],[0,1.20*w/h,0,0],[0,0,-1.00015,-8],[0,0,-1,0]]) if ortho is None else np.array([[2/ortho,0,0,0],[0,2*w/h/ortho,0,0],[0,0,-1/5000,-1],[0,0,0,1]])
 pr['m'].write((proj@mat).T.astype('f4').tobytes());pr['gain']=gain
 for al,texture,vao,center,name,path,ww in sorted(ms,key=lambda e:(e[0],-np.linalg.norm(e[3]-pos))):
  if mode==1 and al:continue
  ctx.blend_func=gl.SRC_ALPHA,(gl.ONE if ww[3]==0xd3b1d18e else gl.ONE_MINUS_SRC_ALPHA)
  fb.depth_mask=not bool(al)
  pr['blend']=float((bool(al) or bool(ww[7]&0x1000000)) and mode!=2)
  pr['threshold']=.5 if mode==3 or (not al and ww[7]&0x1000000) else 0.
  texture.use();vao.render()
 fb.depth_mask=True
 im=Image.frombytes('RGB',(w,h),fb.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 fb.release()
 return im

