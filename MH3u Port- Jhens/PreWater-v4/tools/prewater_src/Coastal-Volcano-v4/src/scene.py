"""Convert the daytime Cafe scenery to little-endian Switch stage resources."""
from fields import *
from tower import MOD,MRL,TEX,namehash,source,model,library
from port import arc
import sdl
def dome(lake=False):
    w,h=(96,48) if lake else (48,24)
    u,v=np.meshgrid(np.linspace(0,1,w+1),np.linspace(0,1,h+1))
    a=(u-.5)*2*np.pi
    b=(.5-v)*np.pi
    direction=np.stack([np.sin(a)*np.cos(b),np.sin(b),-np.cos(a)*np.cos(b)],-1).reshape(-1,3)
    p=(direction*21300).astype('<f4')
    uv=np.stack([u,1-v],-1).reshape(-1,2)
    if lake:
        uv[:,1]=np.clip(.5+b.ravel()/1.88,.008,.992)
    c=np.full((len(p),4),112 if lake else 108,'u1')
    c[:,3]=255
    tri=[]
    for j in range(h):
        for i in range(w):
            k=(w+1)*j+i
            if j:tri.append((k,k+w+1,k+1))
            if j<h-1:tri.append((k+1,k+w+1,k+w+2))
    tri=np.array(tri)
    q=p[tri]
    if np.cross(q[0,1]-q[0,0],q[0,2]-q[0,0])@q[0,0]>0:tri=tri[:,::-1]
    key='Lake' if lake else 'AshSky'
    return True,'XfB_'+key,'stage/m42d/sky/'+key+'_BM',False,p,-direction,uv,c,tri.ravel()

def sky():
    # The coastal clouds and volcano have a gradient backdrop.
    t=np.linspace(0,1,512)
    c=np.array([[56,66,96],[90,105,134],[148,151,165],[218,177,142],[134,100,90],[75,55,50]])
    b=np.full((512,64,4),255,np.uint8)
    for i in range(3):
        b[:,:,i]=np.interp(t,[0,.22,.4,.51,.61,1],c[:,i])[:,None]
    return tex.encode_gu(b,'bc1')
def cafe_meshes(a,raw=False):
    rows=stage(a)
    placements=sdl.placements(a)
    for obj,(n,t,d) in enumerate(rows):
        if t!=MOD or not n.startswith('stage'):continue
        key=n.split('/')[-1]
        aux=key!=f'm05a{a:02}d' and 'suimen' not in key
        shift=0.;scale=1.
        if aux:
            if key=='m05-s00':continue # transient effects without a stage placement
            assert len(placements[n])==1,n
            props=placements[n][0]
            assert not np.any(props.get('mInitRot',0)) and not np.any(props.get('mRot',0))
            shift=props.get('mInitPos',props.get('mPos',0.))
            scale=props.get('mScale',1.)
            if props.get('mTransparency',1.)==0:continue
        mrl=next(b for k,t,b in rows if k==n and t==MRL)
        _,_,nm,nt,_,to,mo=struct.unpack_from('>4s6I',mrl)
        paths=[mrl[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(to,mo,76)]
        refs={}
        for i in range(nm):
            w=struct.unpack_from('>15I',mrl,mo+60*i)
            x,y,k=struct.unpack_from('>III',mrl,w[13]+24)
            if x>>28!=3 or not 0<y<=nt:continue
            refs[w[1]]=paths[y-1],w[3]
        magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
        assert magic==b'\0DOM' and ver==230
        names=[d[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
        for i in range(nm):
            m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
            mat=m[2]>>8&4095
            name=names[mat]
            if m[6]==0x82917009:continue
            path,state=refs[namehash(name)]
            if 'GSM_HQ' in path:continue
            assert m[6]==0x59dc400b and m[8]%3==0
            v=np.frombuffer(d,'u1',m[1]*28,ov+m[5]+28*m[4]).reshape(-1,28)
            idx=np.frombuffer(d,'>u2',m[8],oi+m[7]*2).astype(int)-m[4]
            assert idx.min()>=0 and idx.max()<m[1]
            p=v[:,:12].copy().view('>f4').astype('<f4')
            uv=v[:,16:24].copy().view('>f4').astype('<f4')
            normal=v[:,12:15].view('i1').astype(float)
            colors=v[:,24:].copy()
            if aux:
                p*=scale
                p+=shift
                name+=f'_SP{obj:03}_{mat:03}'
            r=np.linalg.norm(p,axis=1)
            blend=name.startswith('XfBA') or state!=0x62b2d095
            if not blend:colors[:,3]=255
            if state==0xd3b1d09c:colors[:,3]//=5
            if a<=3 and "-sora" in path:blend=True
            if raw:
                yield False,name,path,blend,p,normal,uv,colors,idx
                continue

            # Cafe decals sit exactly on terrain. Offset sublayers along
            # local normals to avoid alternate stripes and hard triangle edges
            # with GU's forward depth test. This never moves solid terrain.
            if blend and r.max()<16500 and (normal[:,1].mean()>86 or colors[:,3].min()<200):
                p+=normal*(1.55/127)
            # Preserve the dark end of the original vertex colors. Apply a
            # soft knee to highlights and lower the distant layer as well.
            rgb=colors[:,:3].astype(float)
            sun=a in (0,1,2,3)
            near=(rgb-np.maximum(rgb-65.,0.)*.45)*[1.035,1.01,.97] if sun else rgb-np.maximum(rgb-52.,0.)*.59
            farweight=np.clip((r-8000.)/7500.,0.,1.)[:,None]
            farcolor=rgb-np.maximum(rgb-51.,0.)*.57 if sun else rgb-np.maximum(rgb-39.,0.)*.74
            colors[:,:3]=np.rint(near*(1-farweight)+farcolor*farweight).clip(0,104 if sun else 85)
            if a==0:
                k=path.split('/')[-1].replace('m05a00d-t-','').removesuffix('_BM')
                if k in ('kazan-enkei2_a','kazan-enkei2_b','kazan-enkei'):
                    colors[:,:3]=np.rint(rgb*[.59,.66,.75]+[31,29,28]).clip(0,75)
                if k in ('kazanjimen_a','kazanjimen_b'):
                    # Replace the black far fog fade with atmospheric fill.
                    colors[:,:3]=np.rint(rgb*[.58,.57,.58]+[26,24,24]).clip(0,79)
                if k=='kazan':
                    colors[:,:3]=np.rint(rgb*[1.08,1.02,.99]+[35,28,21]).clip(0,119)
                if k=='m05a00d-b06':
                    colors[:,:3]=np.rint(rgb*[.56,.61,.61])
                    colors[:,3]//=2
                if k=='umi':colors[:,:3]=[70,72,79]
                if k=='enkeijimen':colors[:,:3]=[49,43,44]
                far=r>11500
                delta=r[far]-11500.
                p[far]*=((11500.+7000.*delta/(delta+7000.))/r[far])[:,None]
                yield False,name,path,blend,p,normal,uv,colors,idx
                continue
            if a==3 and 'yougan3_BM' in path:
                # The distant tip of this lava decal extends above the
                # compressed silhouette. Fade it into the distant lava bed.
                colors[:,3]=np.rint(colors[:,3]*np.clip((25000-r)/7600,0,1))
            if a==10:
                # Preserve the depth below both the upper path and the
                # secret shelf. A spherical fit puts the lava above the shelf.
                below=p[:,1].copy()
            far=r>11500
            p[far]*=((11500+5400*(1-np.exp(-(r[far]-11500)/13750)))/r[far])[:,None]
            if a==10:
                lower=below<-7800
                p[lower,1]=-7800-6100*(1-np.exp((below[lower]+7800)/22000))
                p[~lower,1]=np.minimum(p[~lower,1],below[~lower])
            # Radial compression can put the sky and distant mountain
            # cards on top of each other. Keep enclosing shells outside
            # the silhouettes and the clouds in front of the sky.
            if r.min()>42000 and p[:,1].max()>9000:
                if ('sora_kumo' in path or 'kumoalfa' in path or 't-kumo_BM' in path):
                    p*=1.07
                elif ('sora' in path or a in (0,1,2,3) and np.ptp(p[:,0])>23000):
                    p*=1.20 if not (a==5 and name.startswith('XfBA')) else 1.10
            # The opaque Cafe sky shells sit in front of the fallback dome.
            # Preserve the mesa band, opening up the blue and the sunlit clouds.
            if sun and np.linalg.norm(p,axis=1).max()>19700 and p[:,1].max()>7000:
                blue=np.clip(p[:,1:2]/4500,0,1)
                colors[:,:3]=np.rint(colors[:,:3]*([1.47,1.48,1.51]+blue*[-.19,.018,.14])).clip(0,127)
            # On Cafe the constant-UV sky shell is lit by the environment
            # pass. Blend clouds over a warm horizon instead of a black cap.
            if a<=3 and '-sora' in path:
                blend=True
                colors[:,:3]=np.maximum(colors[:,:3],78)
                colors[:,3]=np.minimum(colors[:,3],30 if np.ptp(uv[:,0])<.12 else 130)
            if a<=3 and ('-umi' in path or 'kazan-enkei' in path):
                colors[:,:3]=np.maximum(colors[:,:3],52 if '-umi' in path else 34)
            yield False,name,path,blend,p,normal,uv,colors,idx
