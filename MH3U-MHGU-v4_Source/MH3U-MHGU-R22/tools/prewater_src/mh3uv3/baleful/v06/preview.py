"""Orthographic armor diagnostic using actual GU vertices, UVs and material flags.
Approximates albedo and alpha testing. No game renderer or screenshots used.
"""
from gear6 import *
from ref.tools_tex import decode
from ref.tools_mod import parse
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def sample(tex,uv):
    h,w=tex.shape[:2]
    x,y=(uv*[w,h]-.5).T
    a,b=np.floor(x).astype(int),np.floor(y).astype(int)
    fx,fy=(x-a)[:,None],(y-b)[:,None]
    return ((1-fy)*((1-fx)*tex[b%h,a%w]+fx*tex[b%h,(a+1)%w])+
              fy*((1-fx)*tex[(b+1)%h,a%w]+fx*tex[(b+1)%h,(a+1)%w]))
def render(data,yaw=8,flip=False):
    rows=read(data)[1];m=parse(one(rows,MOD));mrl=one(rows,MRL)
    mats={w[1]:(w,r) for q,w,r in materials(mrl)}
    tex=decode(rows[0][2])
    pitch=.08; a=np.radians(yaw);c,s=np.cos(a),np.sin(a)
    basis=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    c,s=np.cos(pitch),np.sin(pitch)
    basis=np.array([[1,0,0],[0,c,-s],[0,s,c]])@basis
    W,H=560,1000
    shade=np.full((H,W,3),[215,210,197],float)
    depth=np.full((H,W),-1e6)
    for mesh in m['mesh_list']:
        if mesh['stride']!=28:continue
        mat=m['material_names'][mesh['material']]
        w,r=mats[zlib.crc32(mat.encode())^0xffffffff]
        alpha=bool(w[7]&0x1000000) and r[13][1]==FRAG
        limit=(w[7]>>8)&255
        st=mesh['vertexStart']
        v=np.frombuffer(m['vb'],'u1',mesh['numVertices']*28,mesh['streamOff']+28*st).reshape(-1,28)
        vs=v[:,:6].copy().view('<i2')/32767.
        ib=np.array(m['invbind'][0]).reshape(4,4).T
        pos=(vs@ib[:3,:3].T+ib[:3,3])@basis.T
        pos[:,:2]=pos[:,:2]*[9,-9]+[W/2,18]
        norm=v[:,8:11].view('i1').astype(float)@basis.T/127
        uv=v[:,20:24].copy().view('<f2').astype(float)
        if flip:uv[:,1]=1-uv[:,1]
        idx=np.frombuffer(m['ib'],'<u2',mesh['numIndices'],mesh['indexStart']*2)
        assert len(idx)%4==3 and np.all(idx[3::4]==65535)
        faces=np.append(idx,65535).reshape(-1,4)[:,:3]-st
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
    return Image.fromarray(shade.clip(0,255).astype('uint8')),depth>-1e5

def test(srcX,srcZ,folder=Path('dist')):
    img=Image.new('RGB',(1096,686),'#f6f4ef');draw=ImageDraw.Draw(img)
    def label(x,y,txt,pt=17,ink='#192832',bold=False,anchor='la'):
        font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',pt)
        draw.text((x,y),txt,font=font,fill=ink,anchor=anchor)
    label(32,22,'Gigginox Leggings X and Z',30,bold=True)
    label(33,66,'Smithy armor models   /   Offline material comparison',17,'#475d65')
    for i,src in enumerate((srcX,srcZ)):
        k=path('m',564+2*i,'leg')
        old=original(src,k);new=original(folder/ARCHIVE,k)
        for j,data in enumerate((old,new)):
            x=32+528*i+256*j
            model,mask=render(data)
            if j==0:before=mask
            else:
                assert not np.any(before & ~mask) and mask.sum()>before.sum()
                print('PASS',k,int((mask & ~before).sum()),'additional covered samples. No lost silhouette samples in this view.')
            img.paste(model.resize((248,443),Image.Resampling.LANCZOS),(x,158))
            label(x,126,'v5   Before' if not j else 'v6   Updated',17,'#4a555a' if not j else '#016d60',True)
        label(32+528*i,92,'Leggings '+('X' if i==0 else 'Z'),21,bold=True)
    label(32,629,'Rendered from the armor archives. The preview approximates lighting and alpha testing.',16,'#495e65')
    img.save(folder/'Leggings-comparison.png')
if __name__=='__main__':test(Path(sys.argv[1]),Path(sys.argv[-1]))
