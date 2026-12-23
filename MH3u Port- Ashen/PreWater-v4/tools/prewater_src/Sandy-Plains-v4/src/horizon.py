"""Render Area 1's distant scenery at its original Cafe distances.
Use an indexed cylindrical view for the distant lake rather than shrinking
the reflection shell through the mountains. The walkable mesh stays 3-D.
"""
from fields import *
from tower import TEX

def distant(a,p):
    return a==1 and np.linalg.norm(p,axis=1).min()>8500

def panorama(rows):
    import moderngl as gl
    from scipy.ndimage import map_coordinates
    context=gl.create_standalone_context(backend='egl')
    w,h=768,1536
    buf=context.simple_framebuffer((w,h));buf.use()
    context.enable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
    context.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    pr=context.program(vertex_shader="""#version 330
    uniform mat4 matrix;
    in vec3 p; in vec2 t; in vec4 c;
    out vec2 uv; out vec4 col; out vec3 pos;
    void main(){ gl_Position=matrix*vec4(p,1.); pos=p; uv=t; col=c; }
    """,fragment_shader="""#version 330
    in vec2 uv; in vec4 col; in vec3 pos; uniform sampler2D img;
    uniform int mode; out vec4 result;
    void main(){
        vec4 color=texture(img,uv)*col;
        float dist=length(pos.xz);
        vec3 haze=vec3(.69,.75,.74);
        float fog=smoothstep(16000.,115000.,dist);
        vec3 rgb=mix(color.rgb,haze,.43*fog);
        if(mode==2){
            float wave=.012*sin(.075*pos.z+.4*cos(pos.x*.003));
            rgb=mix(vec3(.20,.395,.472),vec3(.54,.69,.735),smoothstep(9000.,57000.,dist))+wave;
            result=vec4(rgb,.78);
        }else{ result=vec4(rgb,mode==1?color.a:1.); }
    }
    """)
    cache={};draws=[]
    data={n:b for n,t,b in stage(1) if t==TEX}
    for _,name,path,blend,p,n,uv,c,idx in rows:
        if not distant(1,p):continue
        if p[:,1].min()>150000:continue # Off-stage animated flock, no fixed placement.
        texname=path.split('-')[-1]
        lake=texname=='suimen_BM'
        if lake and p[:,1].max()>0:continue # reflection backdrop, inverted ground
        if path not in cache:
            image=cafe_tex(data[path])
            texobj=context.texture(image.shape[1::-1],4,image.tobytes())
            texobj.build_mipmaps();cache[path]=texobj
        coords=uv.copy();coords[:,1]=1-coords[:,1]
        col=c.astype(float)/[127,127,127,255]
        values=np.concatenate([p,coords,col],1)[idx].astype('f4')
        obj=context.vertex_array(pr,[(context.buffer(values.tobytes()),'3f 2f 4f','p','t','c')])
        draws.append((2 if lake else int(blend),-np.linalg.norm(p.mean(0)),cache[path],obj))
    # Place the original water polygons after the opaque banks and reflections.
    draws.sort(key=lambda row:row[:2])
    output=np.empty((1024,4096,4),'u1');output[:,:,3]=255
    fov=np.tan(np.pi/8)
    height=1.54
    v,u=np.meshgrid(np.linspace(1,-1,1024,endpoint=False)-1/1024,(np.arange(512)+.5)/512-.5,indexing='ij')
    theta=u*np.pi/4
    sample=[(np.tan(v*.94)/np.cos(theta)/height+1)*(h/2)-.5,(np.tan(theta)/fov+1)*(w/2)-.5]
    for j in range(8):
        angle=(j+.5)*np.pi/4-np.pi
        sn,cs=np.sin(angle),np.cos(angle)
        view=np.array([[cs,0,sn,0],[0,1,0,-180],[-sn,0,cs,0],[0,0,0,1]])
        proj=np.array([[1/fov,0,0,0],[0,1/height,0,0],[0,0,-1.0001,-16],[0,0,-1,0]])
        pr['matrix'].write((proj@view).T.astype('f4').tobytes())
        buf.depth_mask=True;buf.clear(.52,.715,.84,1)
        for mode,dist,t,obj in draws:
            buf.depth_mask=mode==0
            t.use();pr['mode']=mode;obj.render()
        rgb=np.frombuffer(buf.read(),'u1').reshape(h,w,3)
        pixels=np.stack([map_coordinates(channel,sample,order=1,mode='nearest') for channel in rgb.transpose(2,0,1)],-1)
        towards_sky=np.clip((v[:,:,None]-.015)*1.9,0,1)
        pixels=pixels*(1-.45*towards_sky)+np.array([41,115,177])*.45*towards_sky
        output[:,512*j:512*(j+1),:3]=np.clip(pixels,0,232).astype('u1')
    context.release()
    return output
