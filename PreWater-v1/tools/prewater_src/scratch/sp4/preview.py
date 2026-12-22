from mats import *
import moderngl as gl
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
w,h=800,400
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
mrl._REC[34]={}
rows=list(port.arc(Path('scratch/sp4/a'+sys.argv[1]+'.arc').read_bytes()))
meshes=[]
for n,t,d in rows:
 if t!=MOD:continue
 g=mod.parse(d)
 mm=mrl.read(next(b for nn,t,b in rows if nn==n and t==MRL))
 lib={mt['name']:mm['textures'][mt['params'][10][2]-1][1].replace('\\','/') for mt in mm['mats']}
 for mesh in g['mesh_list']:
  path=lib[mrl.name_hash(g['material_names'][mesh['material']])]
  rgb=tex.decode(next(b for name,t,b in rows if name==path))
  texture=ctx.texture(rgb.shape[1::-1],4,rgb.copy().tobytes())
  texture.build_mipmaps()
  v=np.frombuffer(g['vb'],'u1').reshape(-1,24)
  idx=np.frombuffer(g['ib'],'<u2')[mesh['indexStart']:][:mesh['numIndices']+1].reshape(-1,4)[:,:3].ravel()
  p=v[idx,:12].copy().view('<f4');uv=v[idx,16:20].copy().view('<f2');col=v[idx,20:].copy()/255
  buff=ctx.buffer(np.concatenate([p,uv,col],axis=1).astype('f4').tobytes())
  vao=ctx.vertex_array(pr,[(buff,'3f 2f 4f','x','t','c')])
  meshes.append((mesh['alpha'],texture,vao,p.mean(0)))
def draw(pos,yaw,pitch,tag):
 pos=np.array(pos,float)
 fb.clear(.7,0,.3,1)
 d=np.deg2rad(yaw)
 f=np.array([np.sin(d),pitch,-np.cos(d)])
 f/=np.linalg.norm(f)
 right=np.cross(f,[0,1,0]);right/=np.linalg.norm(right)
 mat=np.eye(4)
 mat[:3,:3]=[right,np.cross(right,f),-f]
 mat[:3,3]=-mat[:3,:3]@pos
 proj=np.array([[.99,0,0,0],[0,1.98,0,0],[0,0,-1.0003,-8],[0,0,-1,0]])
 pr['m'].write((proj@mat).T.astype('f4').tobytes())
 for al,texture,vao,center in sorted(meshes,key=lambda e:(e[0],-np.linalg.norm(e[3]-pos))):
  fb.depth_mask=not bool(al)
  pr['blend']=float(bool(al))
  texture.use();vao.render()
 fb.depth_mask=True
 Image.frombytes('RGB',(w,h),fb.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('scratch/sp4/v'+tag+'.png')
if sys.argv[1]=='00': draw([-1850,-70,-1250],121,-.17,'a')
elif sys.argv[1]=='01':
 draw([100,255,-2100],37,-.14,'lake')
 draw([100,255,-2100],305,-.17,'valley')
elif sys.argv[1]=='03':
 draw([2780,250,940],90,-.075,'3to2')
 draw([695,247,-3930],0,-.08,'3to4')
elif sys.argv[1]=='05':draw([150,250,290],16,-.14,'05')
elif sys.argv[1]=='10':draw([1150,225,-250],25,-.08,'10')
else:draw([1000,290,1800],-33,-.09,sys.argv[1])
