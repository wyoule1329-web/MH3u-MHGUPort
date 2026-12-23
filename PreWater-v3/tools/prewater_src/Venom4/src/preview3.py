"""Independent static checks of texture, skinning, and target-cell selection."""
from posecheck import *
from ludroth import crc,one
import moderngl as gl
from PIL import Image,ImageDraw,ImageFont
ctx=gl.create_standalone_context(backend='egl')
ctx.enable(gl.DEPTH_TEST)
prog=ctx.program(vertex_shader="""#version 330
in vec3 pos;
in vec2 texcoord;
out vec2 uv;
void main(){gl_Position=vec4(pos,1.0);uv=texcoord;}""",fragment_shader="""#version 330
in vec2 uv;
uniform sampler2D surface;
uniform float cutoff;
uniform float gain;
out vec4 rgba;
void main(){
 vec4 t=texture(surface,uv);
 if(t.a<cutoff)discard;
 vec3 p=vec3(gl_FragCoord.xy,gl_FragCoord.z*1300.);
 vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 float light=0.74+0.46*max(0.,dot(n,normalize(vec3(-0.3,0.7,0.72))));
 rgba=vec4(gain*t.rgb*light,1.);
}""")
def render(rows,size,coords=None,view=None,show=(0,)):
    W,H=size
    fb=ctx.simple_framebuffer((W*2,H*2))
    fb.use();fb.clear(24/255,34/255,45/255,1.)
    name,md=next((n,b)for n,t,b in rows if t==MOD and not n.startswith('effect'))
    m=mod.parse(md)
    mat=next(b for n,t,b in rows if t==MRL and n==name)
    slots={}
    for i in range(f.u(mat,8)):
        w=struct.unpack_from('<15I',mat,f.u(mat,24)+60*i)
        if coords is None:
            texid=next(f.u(mat,a+4)for a in range(w[13],w[13]+12*(w[6]&4095),12)if f.u(mat,a)==0x371dcdc3)
            path=f.cstr(mat,40+(texid-1)*76).replace('\\','/')
            slots[w[1]]=path,(w[7]>>8&255)/255 if w[7]&0x1000000 else 0
    groups=[]
    for x in m['mesh_list']:
        if x['stride']!=28 or x['group']not in show:continue
        vs=x['vertexStart']
        v=np.frombuffer(m['vb'],'u1',28*x['numVertices'],x['streamOff']+28*vs).reshape(-1,28)
        p=v[:,:6].copy().view('<i2').astype(float)/32767*m['invbind'][0][0]+m['aabb'][:3] if coords is None else coords[vs:vs+len(v)].copy()
        uv=v[:,20:24].copy().view('<f2')
        if coords is None:
            path,cut=slots[crc(m['material_names'][x['material']])]
            p=p@Rotation.from_euler('yx',[10,7],degrees=True).as_matrix().T
        else:
            path=name+'_BM';cut=0
            p=p[:,[2,1,0]]*[1,1,-1]
        ix=np.array(strip_triangles(m['ib'],x['indexStart'],x['numIndices'])).ravel()-vs
        groups.append((np.c_[p,uv][ix],path,cut))
    allp=np.vstack([g[:,:3]for g,_,_ in groups])
    if view is None:
        center=(allp.min(0)+allp.max(0))*.5
        zoom=.92*min([W,H]/np.ptp(allp,axis=0)[:2])
    else:center,zoom=view
    for g,path,cut in groups:
        g[:,:3]=(g[:,:3]-center)*[2*zoom/W,2*zoom/H,-.0016]
        pic=np.array(tex.decode(one(rows,TEX,path)))
        img=ctx.texture((pic.shape[1],pic.shape[0]),4,pic.tobytes())
        img.use();img.build_mipmaps()
        buf=ctx.buffer(g.astype('f').tobytes())
        va=ctx.simple_vertex_array(prog,buf,'pos','texcoord')
        prog['cutoff']=cut;prog['gain']=1.18 if coords is not None else 1.
        va.render(gl.TRIANGLES)
        va.release();buf.release();img.release()
    out=Image.frombytes('RGB',(W*2,H*2),fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    fb.release()
    return out.resize(size,Image.Resampling.LANCZOS)
def make():
    a,m,p,frames=data()
    out=Image.new('RGB',(1248,951),'#101922')
    draw=ImageDraw.Draw(out)
    def label(x,y,txt,size=20,color='#ECF1F4',bold=False):
        font='/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf'
        draw.text((x,y),txt,font=ImageFont.truetype(font,size),fill=color)
    label(32,19,'Venom Hunts   /   V3',36,bold=True)
    label(34,75,'Great Wroggi     •     Same reference pose, different hip weights',23,'#F3B666',True)
    for j,coords in enumerate(frames[0][2]):
        x=32+j*600
        out.paste(render(a,(584,227),coords,([-160,-60,0],.618)),(x,123))
        label(x+15,132,['V2','V3'][j],20,'#b6cadc',True)
    with zipfile.ZipFile(PACK)as z:
        label(32,374,'Ludroth Z     /     Blademaster and Gunner',23,'#D2AEF3',True)
        for k,part in enumerate(['helm','body']):
            for j,num in enumerate([543,544]):
                for i,sex in enumerate('mf'):
                    x=32+300*(2*j+i);y=421+183*k
                    rows=list(arc(z.read(ROOT+NX+f'arc/player/com/{sex}/{num}/{part}.arc')))
                    out.paste(render(rows,(284,175)),(x,y))
                    if k==0:label(x+10,y+8,sex.upper(),15,'#B3BDC9',True)
        sheet=np.asarray(tex.decode(z.read(ROOT+NX+'mhgu_de/micon_hd.tex')))
        for j,(k,name) in enumerate([(38,'Great Wroggi'),(39,'Purple Ludroth')]):
            x=32+600*j
            X,Y=k%7*144,k//7*144
            icon=Image.fromarray(sheet[Y:Y+144,X:X+144]).resize((88,88),Image.Resampling.LANCZOS)
            out.paste(icon,(x,800),icon)
            label(x+110,810,'TARGET CAMERA',15,'#91A6BA',True)
            label(x+110,837,name,23,bold=True)
    label(32,906,'Offline preview from the V3 files. In-game lighting, dye, animation and HUD placement may differ.',18,'#ABC0D1')
    out.save('Venom3/build/preview.png')
if __name__=='__main__':make()
