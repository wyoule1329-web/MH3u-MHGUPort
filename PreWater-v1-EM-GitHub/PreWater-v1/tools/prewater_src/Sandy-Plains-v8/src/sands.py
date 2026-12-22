"""Continuous Area 10 sand UVs and fades across the original tile boundaries."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates

# These are the original 3U playable-floor surfaces. Higher ledges, shadows,
# the pit walls and background all use their own mappings.
SAND={13:0,19:0,24:0,7:1,20:1,25:1,28:2,23:2,21:3}
TILES={'XfB_W__m01_'+str(n):i for n,i in SAND.items()}
FADE={'XfBAW_0__m01_'+str(n) for n in (5,6,9,10)}
NAMES=['t-jimen1_BM','00-jimen-gitai_BM','t-05_BM','t-jimen8_BM']
def uv_for(p,k):
    # Use a single world-space projection per material. Vary the grain
    # direction gradually. All copies of an edge use the exact same UVs.
    x,y,z=p.astype(float).T
    a=(.29,-.38,.17,-.14)[k]
    size=(598,785,685,710)[k]
    u=(x*np.cos(a)+z*np.sin(a)+48*np.sin(z*.0022+x*.0008)+19*np.sin(x*.0033))/size
    v=(x*np.sin(a)-z*np.cos(a)+43*np.sin(x*.0021-z*.0009)+18*np.cos(z*.0029))/size
    return np.stack([u,v],axis=1).astype('<f4')

def coverage(p,tri,kind):
    # Sample native material footprints in the XZ plane rather than counting
    # vertices, since terrain patch triangulation density varies by a factor of 4.
    step=24.
    h=np.zeros((4,840,840),np.float64)
    xy=p[:,::2].astype(float)/step+420
    for q,k in zip(xy[tri],kind):
        a,b,c=q;b=b-a;c=c-a
        det=b[0]*c[1]-b[1]*c[0]
        if det>-.0005:continue
        i,j=np.maximum(0,np.ceil(q.min(0))).astype(int)
        m,n=np.minimum(840,np.ceil(q.max(0))).astype(int)
        if m<=i or n<=j:continue
        x=np.arange(i,m)[:,None]-a[0]
        z=np.arange(j,n)[None,:]-a[1]
        f=(x*c[1]-z*c[0])/det;g=(z*b[0]-x*b[1])/det
        h[k,i:m,j:n]=np.maximum(h[k,i:m,j:n],(f>=-.00001)&(g>=-.00001)&(f+g<=1.00001))
    # Relax square tile borders, keeping the original white sand deposits
    # and the softer infield. The same weights apply on both sides of a join.
    x,z=p[:,::2].astype(float).T
    dx=122*np.sin(z/540+x/1270)+48*np.cos(x/293-z/300)
    dz=138*np.cos(x/612-z/1170)+52*np.sin(z/373+x/265)
    at=xy.T+np.stack([dx,dz])/step
    weight=np.array([map_coordinates(gaussian_filter(v,s/step),at,order=1,mode='nearest')
                     for v,s in zip(h,(261,261,211,188))]).T
    weak=weight.sum(axis=1)<1.e-5
    weight[weak,0]=1.
    weight/=weight.sum(1,keepdims=True)
    weight[weight<.015]=0.
    weight/=weight.sum(1,keepdims=True)
    return weight

def retile(rows):
    base=[];kept=[];paths={};removed=set()
    for r in rows:
        name=r[1]
        if name in FADE:
            removed.add(name);continue
        if name not in TILES:
            kept.append(r);continue
        j=TILES[name]
        assert r[2].endswith(NAMES[j]) and not r[3]
        paths[j]=r[2]
        base.append(r)
    assert set(paths)==set(range(4)) and removed==FADE
    # Keep the native triangles, including the welded floor rim. Give
    # shared vertices a single normal and lighting value, even at UV cuts.
    pp=[];nn=[];cc=[];faces=[];kind=[];count=0
    for _,name,path,bl,p,n,uv,c,ix in base:
        pp.append(p);nn.append(n);cc.append(c)
        f=ix.reshape(-1,3);faces.append(f+count);count+=len(p)
        kind.extend([TILES[name]]*len(f))
    p,ii=np.unique(np.vstack(pp),axis=0,return_inverse=True)
    ii=ii.ravel();tri=ii[np.vstack(faces)];cnt=np.bincount(ii)
    def mean(parts):
        part=np.vstack(parts)
        return np.stack([np.bincount(ii,weights=col)/cnt for col in part.T],axis=1)
    n=mean(nn);c=np.rint(mean(cc)).astype('u1')
    weights=coverage(p,tri,np.asarray(kind))
    # Source-over on the same triangles as the base, with the normal GU
    # decal raster state. Only emit layers whose coverage is nonzero.
    active=(weights[tri].max(axis=1)>0)
    first=active.argmax(axis=1)
    counts=[]
    for k in range(4):
        alpha=weights[:,k]/np.maximum(weights[:,:k+1].sum(1),1.e-12)
        uv=uv_for(p,k)
        for overlay in (False,True):
            mask=active[:,k] & (first<k if overlay else first==k)
            if not mask.any():continue
            ids,ix=np.unique(tri[mask].ravel(),return_inverse=True)
            name=('XfBAW_0__SPFade' if overlay else 'XfB_W__SPSand')+str(k)
            col=c[ids].copy()
            if overlay:col[:,3]=np.rint(alpha[ids]*255).astype('u1')
            kept.append((False,name,paths[k],overlay,p[ids],n[ids],uv[ids],col,ix.ravel()))
            counts.append((name,int(mask.sum())))
    assert sum(v for k,v in counts if 'Fade' not in k)==len(tri)
    print('Area 10 sand:',len(base),'tile draws,',len(tri),'ground faces,',len(p),'unique positions.',counts)
    return sorted(approach(kept),key=lambda r:(r[3],0 if 'SPFade' in r[1] else 1))


def approach(rows):
    # Keep the approach and the bottom of the rock aprons on the same
    # projection as the surrounding sand. Extend that projection up one row
    # of cliff triangles, fading to rock at the first interior vertices.
    ramp=next(r for r in rows if r[1]=='XfB_W__m01_26')
    ramp[6][:]=uv_for(ramp[4],0)
    xy={v.tobytes() for v in ramp[4]}
    for i,r in enumerate(rows):
        if r[1]!='XfBAW_0__m01_18':continue
        xy.update(v.tobytes() for v,c in zip(r[4],r[7]) if c[3]==255)
        rows[i]=(False,r[1],ramp[2],True,r[4],r[5],uv_for(r[4],0),r[7],r[8])
    feather=[]
    for r in rows:
        if r[1]!='XfB_W__m01_27':continue
        v=r[4];c=r[7]
        contact=np.array([x.tobytes() in xy for x in v])
        weight=np.clip((520.-abs(v[:,1]))/190.,0,1)*np.clip((9650.-np.linalg.norm(v[:,::2],axis=1))/1100,0,1)
        w=weight*contact
        tri=r[-1].reshape(-1,3)
        near=tri[w[tri].max(axis=1)>0]
        if not len(near):continue
        ids,ix=np.unique(near.ravel(),return_inverse=True)
        col=c[ids].copy();col[:,3]=np.rint(255*w[ids]).astype('u1')
        feather.append((False,'XfBAW_0__SPBank',ramp[2],True,v[ids],r[5][ids],uv_for(v[ids],0),col,ix.ravel()))
    assert feather
    return rows+feather
