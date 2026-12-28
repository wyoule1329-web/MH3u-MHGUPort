from tail4 import *
from PIL import Image
import moderngl as gl
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((680,240));fb.use()
ctx.enable(gl.DEPTH_TEST)
shader=ctx.program(vertex_shader='''#version 330
in vec3 p; in vec2 uv;
out vec2 tx;
void main(){
 vec3 q=(p-vec3(12415,6220,9300))/vec3(1800,1800,4200);
 gl_Position=vec4(q.z,0.79*q.y-0.48*q.x,-0.48*q.y-0.79*q.x,1.);
 tx=uv;
}''',fragment_shader='''#version 330
in vec2 tx;
uniform sampler2D atlas;
out vec4 col;
void main(){col=vec4(texture(atlas,tx).rgb,1.);}
''')
g=model(em)
vaos=[]
for i,x,v,p,uv,idx in meshes(g):
 if i not in (29,28,39,11,12):continue
 tri=np.lib.stride_tricks.sliding_window_view(idx-x['vertexStart'],3)
 tri=tri[(tri<len(uv)).all(1)]
 buf=ctx.buffer(np.c_[p,uv][tri.ravel()].astype('<f4').tobytes())
 vao=ctx.vertex_array(shader,[(buf,'3f 2f','p','uv')])
 vaos.append(vao)
for j,b in enumerate([read(em),Path('scratch/mon4.arc').read_bytes()]):
 data=next(b for n,t,b in arc(b) if n.endswith('mod/em037_00_BM'))
 rgba=tex.decode(data)
 a=ctx.texture((1024,1024),4,rgba.tobytes())
 a.use()
 fb.clear(.14,.19,.24,1)
 for vao in vaos:vao.render()
 Image.frombytes('RGB',fb.size,fb.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(f'scratch/tailv{3+j}.png')
