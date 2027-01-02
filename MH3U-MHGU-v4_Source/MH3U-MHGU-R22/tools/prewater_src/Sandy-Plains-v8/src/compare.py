"""Fixed-camera inspection of the actual released GU meshes with a simple unlit shader."""
from pathlib import Path
import numpy as np
import io,base64,sys,struct,zipfile,mod,tex,port,v8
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
def load(a,raw):
 rows=list(port.arc(raw)); meshes=[]
 k=f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
 g=mod.parse(next(b for n,t,b in rows if n==k and t==MOD))
 lib=next(b for n,t,b in rows if n==k and t==MRL)
 magic,ver,nm,nt,_,to,mo=struct.unpack_from('<4s6I',lib)
 images={}
 v=np.frombuffer(g['vb'],'u1').reshape(-1,24)
 for mesh in g['mesh_list']:
  name=g['material_names'][mesh['material']]
  w=struct.unpack_from('<15I',lib,mo+60*mesh['material'])
  j=struct.unpack_from('<I',lib,w[13]+124)[0]-1
  path=lib[to+76*j+12:to+76*j+76].split(b'\0')[0].decode().replace(chr(92),'/')
  if path not in images:
   rgb=tex.decode(next(b for n,t,b in rows if n==path and t==TEX))
   texture=ctx.texture(rgb.shape[1::-1],4,rgb.copy().tobytes());texture.build_mipmaps()
   images[path]=texture
  idx=np.frombuffer(g['ib'],'<u2')[mesh['indexStart']:][:mesh['numIndices']+1].reshape(-1,4)[:,:3].ravel()
  p=v[idx,:12].copy().view('<f4');uv=v[idx,16:20].copy().view('<f2');col=v[idx,20:].copy()/255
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
 proj=np.array([[1.20,0,0,0],[0,1.20*w/h,0,0],[0,0,-1.0003,-8],[0,0,-1,0]]) if ortho is None else np.array([[2/ortho,0,0,0],[0,2*w/h/ortho,0,0],[0,0,-1/5000,-1],[0,0,0,1]])
 pr['m'].write((proj@mat).T.astype('f4').tobytes());pr['gain']=gain
 for al,texture,vao,center,name,path,ww in sorted(ms,key=lambda e:(e[0],-np.linalg.norm(e[3]-pos))):
  if mode==1 and al:continue
  fb.depth_mask=not bool(al)
  pr['blend']=float(bool(al) and mode!=2)
  pr['threshold']=.5 if mode==3 else 0.
  texture.use();vao.render()
 fb.depth_mask=True
 im=Image.frombytes('RGB',(w,h),fb.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 fb.release()
 return im

def report(prev,new,dest):
    views=[(8,[4800,670,-5710],-169,-.68,'Sand at the cliff edge','Follow the narrow bright line at the foot of the shadow. The boundary between coarse and fine sand also runs across this slope.'),
           (10,[-1310,180,1120],42,-.33,'The bone bed','Look beneath the scattered bones. The original dark soil now continues through the middle of the patch.'),
           (5,[2350,90,550],-4,-.12,'Cave floor','Look just below the rocks, left of centre. A thin line showed through where the two pieces of floor met.')]
    markup=[]
    with zipfile.ZipFile(prev) as a,zipfile.ZipFile(new) as b:
        for slot,pos,yaw,pitch,title,desc in views:
            area=DISPLAY[slot]
            images=[]
            for ver,z in zip([7,8],[a,b]):
                im=render(load(slot,z.read(v8.path(slot))),pos,yaw,pitch)
                buf=io.BytesIO();im.save(buf,format='PNG')
                src=base64.b64encode(buf.getvalue()).decode()
                images.append(f'<img class="v{ver}" src="data:image/png;base64,{src}" alt="Area {area} · V{ver} · {title}" width="960" height="540">')
            markup.append(f"""<section><small>AREA {area}</small><h2>{title}</h2><p>{desc}</p>
            <fieldset><legend>Choose a build for Area {area}</legend>
            <input type="radio" id="old{slot}" name="build{slot}"><label for="old{slot}">V7 · Before</label>
            <input type="radio" class="current" id="new{slot}" name="build{slot}" checked><label for="new{slot}">V8 · After</label>
            <div>{''.join(images)}</div></fieldset></section>""")
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Sandy Plains · Ground comparisons</title><style>
    *{box-sizing:border-box}body{background:#151715;color:#f9efe1;font:16px/1.55 system-ui,sans-serif;max-width:1008px;margin:auto;padding:36px 24px 70px}
    h1,h2{line-height:1.15;margin:6px 0 12px}h1{font-size:clamp(32px,5vw,48px);letter-spacing:-.04em}h2{font-size:27px;letter-spacing:-.02em}
    p{margin:0 0 16px;max-width:75ch;color:#d1cdc2}small{color:#efbd72;font-weight:700;letter-spacing:.13em}
    section{border-top:1px solid #41453b;margin-top:32px;padding-top:24px}
    fieldset{border:none;padding:0;margin:0;min-width:0}input,legend{pointer-events:none;overflow:hidden;clip-path:inset(50%);position:absolute;width:1px;height:1px;opacity:0}
    label{display:inline-block;background:#353830;padding:8px 15px;border-radius:6px;cursor:pointer;font-weight:650;font-size:15px;margin-right:4px}
    input:focus-visible+label{outline:2px solid white;outline-offset:3px}input:checked+label{background:#f1c17a;color:#2e200a}
    div{margin-top:12px}img{width:100%;height:auto;display:block;border-radius:6px}
    .current:checked~div .v7,.current:not(:checked)~div .v8{display:none}
    </style><main><small>MHGU &nbsp; / &nbsp; SANDY PLAINS</small><h1>Ground comparisons</h1>
    <p>Switch between V7 and V8 to compare each location from the same camera. These offline renders use the meshes and textures from the two ZIPs. Lighting and shadows in a hunt may differ.</p>"""+''.join(markup)+'</main></html>'
    dest.write_text(html,encoding='utf8')
    print('Rendered',len(views),'matching camera pairs from the two release archives.')
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
