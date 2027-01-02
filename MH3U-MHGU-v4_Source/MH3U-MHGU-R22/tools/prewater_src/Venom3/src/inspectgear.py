"""Static bind-pose checks. This is not an in-engine shader or camera."""
import moderngl as gl
from ship import *
from PIL import Image
from mod4u2gu import strip_triangles
ctx=gl.create_standalone_context(backend='egl')
w,h=340,248
fb=ctx.simple_framebuffer((w,h))
fb.use()
ctx.enable(gl.DEPTH_TEST)
prog=ctx.program(vertex_shader='''#version 330
in vec3 xy;
in vec2 uv;
out vec2 t;
void main(){
 gl_Position=vec4(xy,1.);
 t=uv;
}
''',fragment_shader='''#version 330
uniform sampler2D skin;
in vec2 t;
out vec4 rgba;
void main(){
 vec4 s=texture(skin,t);
 rgba=vec4(s.rgb,1.);
}''')
def render(rows,side=False):
    fb.clear(.098,.12,.15,1.)
    d=next(b for n,t,b in rows if t==MOD and not n.startswith('effect/'))
    texd=next(b for n,t,b in rows if t==TEX and n.endswith('_BM')and not n.startswith('effect/')and 'common/'not in n)
    m=mod.parse(d);skin=np.array(tex.decode(texd))
    img=ctx.texture((skin.shape[1],skin.shape[0]),4,skin.tobytes())
    img.use();img.build_mipmaps()
    coords=[]
    for mesh in m['mesh_list']:
        if not mesh["drawMode"]&1 or mesh["stride"]!=28:continue
        ix=strip_triangles(m['ib'],mesh['indexStart'],mesh['numIndices'])
        v=np.frombuffer(m['vb'],'u1',mesh['numVertices']*28,mesh['streamOff']+mesh['vertexStart']*28).reshape(-1,28)
        verts=v[:,:6].copy().view('<i2').astype(float)/32767*m['invbind'][0][0]+m['aabb'][:3]
        texcoords=v[:,20:24].copy().view('<f2').astype(float)
        coords.append(np.c_[verts,texcoords][np.array(ix).ravel()-mesh['vertexStart']])
    if not coords:return Image.new("RGB",(w,h))
    arr=np.vstack(coords)
    if side:arr[:,[0,2]]=arr[:,[2,0]]
    p=arr[:,:3];p-=.5*(p.max(0)+p.min(0))
    p[:,1]=p[:,1]*.95-.31*p[:,2]
    p*=.9/max(np.abs(p).max(0)*[1,w/h,.95]);p[:,1]*=w/h;p[:,2]*=-.4
    buf=ctx.buffer(arr.astype('f').tobytes())
    vao=ctx.simple_vertex_array(prog,buf,'xy','uv')
    vao.render(gl.TRIANGLES)
    raw=fb.read(components=3)
    img.release();vao.release();buf.release()
    return Image.frombytes('RGB',(w,h),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if __name__=='__main__':
    z=zipfile.ZipFile(PACK)
    sample=['enemy/em085_13','enemy/ems034_13','player/com/f/542/helm']+[f'player/com/m/{j}/{k}'for j in (541,543) for k in ['helm','body','wst']]+['weapon/w07/102','weapon/w02/123','weapon/w10/103']
    canvas=Image.new('RGB',(3*w,4*h))
    for i,n in enumerate(sample):
        im=render(list(arc(z.read(ROOT+NX+'arc/'+n+'.arc'))),i<2 or i>=9)
        canvas.paste(im,(w*(i%3),h*(i//3)))
    canvas.save('Venom3/build/bind.png')
