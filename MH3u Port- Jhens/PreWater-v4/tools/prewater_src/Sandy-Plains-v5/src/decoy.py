"""The two native GU em056 camouflage meshes, on Sandy Plains' camouflage sand."""
from fields import *
from tower import MOD
from port import arc
import mod
SRC=Path('scratch/sp5/gu/nativeNX/arc/enemy/em056_00.arc')
def mounds(a):
    import huntroutes
    pts=huntroutes.points(47)[0][a]
    for j,(k,deg) in enumerate({6:[(4,-32),(6,59),(8,133)],7:[(5,10),(7,137),(9,85)],8:[(6,35),(8,115),(10,51)]}[a]):
        yield pts[k],deg
def add(a,rows):
    ground=max((r for r in rows if 'gitai' in r[2] and not r[3]),key=lambda r:len(r[4]))
    path=ground[2]
    b=next(d for n,t,d in arc(SRC.read_bytes()) if t==MOD and n.endswith('yama_m05a07d'))
    g=mod.parse(b)
    v=np.frombuffer(g['vb'],'u1').reshape(-1,20)
    xyz=v[:,:12].copy().view('<f4').astype(float)
    uv=v[:,16:].copy().view('<f2').astype(float)
    idx=[]
    for mesh in g['mesh_list']:
        ix=np.frombuffer(g['ib'],'<u2',mesh['numIndices'],mesh['indexStart']*2)
        seq=[]
        for k in ix:
            if k==65535:seq=[];continue
            seq.append(int(k))
            if len(seq)>=3 and len(set(seq[-3:]))==3:idx.append(seq[-3:] if len(seq)%2 else seq[-3:][::-1])
    idx=np.array(idx)
    base=xyz[idx];norm=np.cross(base[:,1]-base[:,0],base[:,2]-base[:,0])
    if norm[:,1].sum()<0:idx=idx[:,::-1]
    for origin,d in mounds(a):
        sn,cs=np.sin(np.deg2rad(d)),np.cos(np.deg2rad(d))
        rot=np.array([[cs,0,sn],[0,1,0],[-sn,0,cs]])
        p=xyz@rot+origin
        # Follow the underlying sand even at the sloping skirt. No solid
        # collision or damage handler. These decoys only load on quest 11279.
        p[:,1]=[floor(a,x)+y*.93-10 for x,y in zip(p,xyz[:,1])]
        # Fit the surrounding sand texture in world space. The effect's
        # default UVs expect GU's moving material and stretch on a static mesh.
        near=np.linalg.norm(ground[4][:,::2]-origin[::2],axis=1).argsort()[:24]
        plane=np.column_stack([ground[4][near,::2],np.ones(len(near))])
        transform=np.linalg.lstsq(plane,ground[6][near],rcond=None)[0]
        uv=np.column_stack([p[:,::2],np.ones(len(p))])@transform
        if np.ptp(uv,axis=0).min()<.18:uv=p[:,::2]/530.
        faces=p[idx];norm=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
        n=np.zeros_like(p)
        for corner in idx.T:np.add.at(n,corner,norm)
        n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],.0001)
        falloff=np.clip((p[:,1]-origin[1])/100,0,1)
        n=n*falloff[:,None]+np.array([0.,1.,0.])*(1-falloff[:,None])
        light=np.clip(1+(.21*n[:,0]+.08*n[:,2]-.06)*falloff,.68,1.09)
        col=np.full((len(p),4),99,'u1')
        col[:,:3]=np.clip(ground[7][near,:3].mean(0)*light[:,None],0,106)
        n*=127
        col[:,3]=255
        rows.append((False,'XfB_SandBlind',path,False,p,n,uv,col,idx.ravel()))
