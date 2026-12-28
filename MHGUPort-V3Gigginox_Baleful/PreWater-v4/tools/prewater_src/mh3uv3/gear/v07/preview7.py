"""Equipment-only diagnostic. Projects the skinned NX meshes from the overlay."""
from poses import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from ref.tools_tex import decode
def sample(tex,uv):
    h,w=tex.shape[:2]
    x,y=(uv*[w,h]-.5).T
    a,b=np.floor(x).astype(int),np.floor(y).astype(int)
    fx,fy=(x-a)[:,None],(y-b)[:,None]
    return ((1-fy)*((1-fx)*tex[b%h,a%w]+fx*tex[b%h,(a+1)%w])+
              fy*((1-fx)*tex[(b+1)%h,a%w]+fx*tex[(b+1)%h,(a+1)%w]))
def scene(z,gender,n):
    weapon=gender=='w'
    if not weapon:
        ref=tm.parse(one(read(z.read(root+armor(gender,n,'body')))[1],M))
        anchors={r['index']:w[:3,3] for r,w in zip(ref['bone_list'],regear.transforms(ref))}
        mats=pose(ref,0)
        for side in [1,-1]:
            k=6 if side==1 else 10
            r=Rotation.from_euler('xyz',[0,0,-side*66],degrees=True).as_matrix()
            t=mats[0].copy()
            t[:3,:3]=r
            t[:3,3]+=anchors[k]-r@anchors[k]
            for j in range(k,k+3):mats[j]=t
    for i,piece in enumerate('lr' if weapon else parts):
        k=wp(32) if weapon else armor(gender,n,piece)
        entries=read(z.read(root+k))[1]
        sel=[(key,t,d)for key,t,d in entries if not weapon or key.endswith('sou_'+piece+'032') or t==T]
        m=tm.parse(one(sel,M))
        params={w[1]:(w,c)for w,b,c in pmrl(sel)}
        mrl=one(sel,L)
        images={key:decode(d)for key,t,d in sel if t==T}
        for mesh in m['mesh_list']:
            if mesh['stride']!=28 or mesh['group']==100:continue
            material=m['material_names'][mesh['material']]
            w,c=params[crc(material)]
            ix=next(b for a,b,_ in c if a==0x371dcdc3)
            off=28+(ix-1)*76+12
            tex=images[mrl[off:off+64].split(b'\0')[0].decode()]
            if '_skin_' in material:
                tex=tex.copy()
                tex[:,:,:3]=[64,68,74]  # neutral display backing
            alpha=bool(w[7]&0x1000000) and c[13][1]==0x8e54a573
            limit=(w[7]>>8)&255
            st=mesh['vertexStart']
            v=np.frombuffer(m['vb'],'u1',mesh['numVertices']*28,mesh['streamOff']+28*st).reshape(-1,28)
            vs,bi,wt=arrays(m,mesh)
            norm=v[:,8:11].view('i1').astype(float)/127
            if weapon:
                ib=np.array(m['invbind'][0]).reshape(4,4).T
                pos=vs@ib[:3,:3].T+ib[:3,3]
                view=Rotation.from_euler('xyz',[-90,(-20 if i else 160),(-14 if i else 14)],degrees=True).as_matrix()
                pos=pos@view.T+[(21 if i else -21),54,0]
            else:
                pos=bend(m,mats,vs,bi,wt)
                rotations=np.array([mats[b['index']][:3,:3]for b in m['bone_list']])
                norm=np.einsum('nmij,nj,nm->ni',rotations[bi],norm,wt)
                view=Rotation.from_euler('yx',[(-19 if n==569 else 19),5],degrees=True).as_matrix()
                pos=(pos-[0,88,0])@view.T+[0,88,0]
            norm=norm@view.T
            uv=v[:,20:24].copy().view('<f2').astype(float)
            faces=np.array(model.strip_triangles(m['ib'],mesh['indexStart'],mesh['numIndices']))-st
            yield pos,uv,norm,faces,tex,alpha,limit

def render(z,g,n):
    W,H=610,1020
    shade=np.full((H,W,3),[233,233,227],float)
    depth=np.full((H,W),-1e6)
    obj=list(scene(z,g,n))
    pts=np.concatenate([s[0]for s in obj])
    mids=(pts.max(0)+pts.min(0))/2
    scale=min((W-24)/np.ptp(pts[:,0]),(H-46)/np.ptp(pts[:,1]),5.45)
    print(g,n,'bounds',pts.min(0).round(),pts.max(0).round(),'scale',round(scale,2))
    for pos,uv,norm,faces,tex,alpha,limit in obj:
        pos[:,:2]=(pos[:,:2]-mids[:2])*[scale,-scale]+[W/2,H/2]
        for f in faces:
            p=pos[f];x,y=np.maximum(0,np.floor(p[:,:2].min(0)).astype(int))
            r0,b=np.minimum([W-1,H-1],np.ceil(p[:,:2].max(0)).astype(int))
            if x>r0 or y>b: continue
            Y,X=np.mgrid[y:b+1,x:r0+1]
            (dx,dy),(ex,ey)=p[1:,:2]-p[0,:2];det=dx*ey-dy*ex
            if abs(det)<1e-8:continue
            x0=X+.5-p[0,0];y0=Y+.5-p[0,1]
            u=(x0*ey-y0*ex)/det;v2=(y0*dx-x0*dy)/det
            mask=(u>=0)&(v2>=0)&(u+v2<=1)
            xx,yy=X[mask],Y[mask]
            bar=np.stack([(1-u-v2)[mask],u[mask],v2[mask]],axis=1)
            z=bar@p[:,2]
            ix=z>depth[yy,xx]
            if not ix.any():continue
            xx,yy,z,bar=xx[ix],yy[ix],z[ix],bar[ix]
            color=sample(tex,bar@uv[f])
            if alpha:
                ix=color[:,3]>limit
                xx,yy,z,bar,color=xx[ix],yy[ix],z[ix],bar[ix],color[ix]
            n=bar@norm[f]
            l=np.clip(n@np.array([-.36,.54,.76]),0,1)[:,None]
            glint=np.clip(n@np.array([-.2,.29,.935]),0,1)[:,None]**20
            rgb=color[:,:3]*(.78+.52*l)+glint*(6+.43*color[:,3:])
            shade[yy,xx]=rgb
            depth[yy,xx]=z
    mask=depth>-1e5
    return Image.fromarray(shade.clip(0,255).astype('uint8')).resize((305,510),Image.Resampling.LANCZOS)

def make():
    panel=Image.new('RGB',(1632,762),'#f8f7f3')
    draw=ImageDraw.Draw(panel)
    def label(x,y,txt,pt=17,ink='#182e3c',bold=False,anchor='la'):
        font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',pt)
        draw.text((x,y),txt,font=font,fill=ink,anchor=anchor)
    label(30,21,'Glacial Agnaktor & Lucent Nargacuga',33,bold=True)
    label(1600,32,'MHGU   /   v7',18,'#31656a',True,'ra')
    with ZipFile(OUT/PATCH) as z:
        for j,(g,n) in enumerate([('w',32),('m',569),('f',569),('m',570),('f',570)]):
            x=30+317*j
            picture=render(z,g,n)
            panel.paste(picture,(x,128))
            if j in (0,1,3):
                end=x+(305 if j==0 else 622)
                draw.line((x,80,end,80),fill='#387071',width=3)
                label((x+end)//2,92,['Dichotomy / Elemenders','Lambent','','Silhouette'][j],19,bold=True,anchor='ma')
            label(x+152,650,('Dual Blades' if g=='w' else ('Male' if g=='m' else 'Female')+'  /  '+('Blademaster' if n==569 else 'Gunner')),17,'#245560',True,'ma')
    draw.line((30,696,1602,696),fill='#c0c9c7',width=1)
    label(31,715,'Offline model preview from the patch files. Lighting is approximate. Hunter faces and hair are omitted.',17,'#4d5c60')
    panel.save(OUT/'Gear-preview.png')
if __name__=='__main__':make()
