from scene import *
import sys
import moderngl as gl
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
w,h=480,240
fb=ctx.simple_framebuffer((w,h))
fb.use()
ctx.enable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
ctx.front_face='ccw'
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
out vec4 rgb;
void main(){
vec4 a=texture(img,uv);
rgb=vec4(a.rgb*clr.rgb*2.,mix(1.,a.a*clr.a,blend));
}''')
import orig
def display(getrows):
 global meshes
 a=int(sys.argv[1]);meshes=[]
 texs={k:cafe_tex(b) for k,t,b in stage(a) if t==TEX and b[13] in (11,12)}
 for j,(_,name,path,al,p,normal,uv,col,idx) in enumerate(getrows(a)):
  if len(sys.argv)>3 and j in [int(i) for i in sys.argv[3:]]:continue
  if al and np.linalg.norm(p,axis=1).max()<16500:
   p=p+normal*.014
  rgb=texs[path]
  texture=ctx.texture(rgb.shape[1::-1],4,rgb.copy().tobytes());texture.build_mipmaps()
  uv[:,1]=1-uv[:,1]
  buff=ctx.buffer(np.concatenate([p,uv,col/255],axis=1)[idx].astype('f4').tobytes())
  vao=ctx.vertex_array(pr,[(buff,'3f 2f 4f','x','t','c')]);meshes.append((al,texture,vao,p.mean(0)))
def draw(pos,yaw,pitch,tag):
 pos=np.array(pos,float)
 fb.clear(.53,.73,.88,1)
 d=np.deg2rad(yaw)
 f=np.array([np.sin(d),pitch,-np.cos(d)])
 f/=np.linalg.norm(f)
 right=np.cross(f,[0,1,0]);right/=np.linalg.norm(right)
 mat=np.eye(4)
 mat[:3,:3]=[right,np.cross(right,f),-f]
 mat[:3,3]=-mat[:3,:3]@pos
 proj=np.array([[.99,0,0,0],[0,1.98,0,0],[0,0,-1.000032,-8],[0,0,-1,0]])
 pr['m'].write((proj@mat).T.astype('f4').tobytes())
 for al,texture,vao,center in sorted(meshes,key=lambda e:(e[0],-np.linalg.norm(e[3]-pos))):
  fb.depth_mask=not bool(al)
  pr['blend']=float(bool(al))
  texture.use();vao.render()
 fb.depth_mask=True
 Image.frombytes('RGB',(w,h),fb.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('scratch/sp3/'+sys.argv[2]+tag+'.png')
display(orig.cafe_meshes if sys.argv[2].startswith('raw') else cafe_meshes)
draw([150,250,290],16,-.14,'new')
