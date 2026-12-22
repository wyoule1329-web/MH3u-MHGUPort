"""Convert the daytime Cafe scenery to little-endian Switch stage resources."""
from fields import *
from tower import MOD,MRL,TEX,namehash,source,model,library
from port import arc
import mod
def dome():
    w,h=48,24
    u,v=np.meshgrid(np.linspace(0,1,w+1),np.linspace(0,1,h+1))
    a=(u-.5)*2*np.pi
    b=(.5-v)*np.pi
    direction=np.stack([np.sin(a)*np.cos(b),np.sin(b),-np.cos(a)*np.cos(b)],-1).reshape(-1,3)
    p=(direction*21300).astype('<f4')
    uv=np.stack([u,1-v],-1).reshape(-1,2)
    c=np.full((len(p),4),127,'u1')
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
    return True,'XfB_DesertDay','stage/m40d/sky/DesertDay_BM',False,p,-direction,uv,c,tri.ravel()

def sky():
    # The transparent clouds / distant mesas have a gradient backdrop.
    t=np.linspace(0,1,512)
    c=np.array([[31,101,183],[65,145,226],[131,198,239],[253,232,189],[213,158,106],[171,131,103]])
    b=np.full((512,64,4),255,np.uint8)
    for i in range(3):
        b[:,:,i]=np.interp(t,[0,.22,.4,.51,.61,1],c[:,i])[:,None]
    return tex.encode_gu(b,'bc1')
def cafe_meshes(a):
    rows=stage(a)
    for n,t,d in rows:
        if t!=MOD or not n.startswith('stage') or (n.split('/')[-1]!=f'm02a{a:02}d' and 'suimen' not in n):continue
        mrl=next(b for k,t,b in rows if k==n and t==MRL)
        _,_,nm,nt,_,to,mo=struct.unpack_from('>4s6I',mrl)
        paths=[mrl[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(to,mo,76)]
        refs={}
        for i in range(nm):
            w=struct.unpack_from('>15I',mrl,mo+60*i)
            x,y,k=struct.unpack_from('>III',mrl,w[13]+24)
            assert x>>28==3 and 0<y<=nt
            refs[w[1]]=paths[y-1],w[3]
        magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
        assert magic==b'\0DOM' and ver==230
        names=[d[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
        for i in range(nm):
            m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
            mat=m[2]>>8&4095
            name=names[mat]
            path,state=refs[namehash(name)]
            if m[6]==0x82917009 or 'GSM_HQ' in path:continue
            assert m[6]==0x59dc400b and m[8]%3==0
            v=np.frombuffer(d,'u1',m[1]*28,ov+m[5]+28*m[4]).reshape(-1,28)
            idx=np.frombuffer(d,'>u2',m[8],oi+m[7]*2).astype(int)-m[4]
            assert idx.min()>=0 and idx.max()<m[1]
            p=v[:,:12].copy().view('>f4').astype('<f4')
            uv=v[:,16:24].copy().view('>f4').astype('<f4')
            normal=v[:,12:15].view('i1').astype(float)
            colors=v[:,24:].copy()
            r=np.linalg.norm(p,axis=1)
            far=r>11500
            p[far]*=((11500+5400*(1-np.exp(-(r[far]-11500)/13750)))/r[far])[:,None]
            blend=name.startswith('XfBA') or state!=0x62b2d095
            if not blend:colors[:,3]=255
            if state==0xd3b1d09c:colors[:,3]//=5
            yield False,name,path,blend,p,normal,uv,colors,idx
def scene(a,read):
    dst=list(arc(read(f'arc/stage/m32d/a{a:02}.arc')))
    rows=list(cafe_meshes(a))
    skyrow=dome();rows.append(skyrow)
    extra={skyrow[2]:sky()}
    names=set(m[2] for m in rows)
    out=[(k,TEX,v) for k,v in extra.items()]
    for n,t,d in stage(a):
        if t==TEX and n in names:
            pixels=cafe_tex(d)
            out.append((n,t,tex.encode_gu(pixels,'bc1' if d[13]==11 else 'bc3')))
    assert {n for n,t,b in out}==names
    rows.sort(key=lambda m:(m[3],-np.linalg.norm(m[4],axis=1).mean()))
    mat=source(arc(read('arc/stage/m34d/a01.arc')),MRL)
    donor=source(dst,MOD)
    scene,mats=model(rows,donor)
    assert len(set(x[0] for x in mats))==len(mats)
    main={MOD:scene,MRL:library(mat,mats,{})}
    # Preserve helper resource names that the host SDL references.
    outside=np.array([[0.,-14000.,0.],[2.,-14000.,0.],[0.,-14000.,2.]])
    hidden=[(False,'XfB_Extra',skyrow[2],False,outside,np.ones((3,3)),np.zeros((3,2)),np.full((3,4),127,'u1'),np.arange(3))]
    second,mats=model(hidden,donor)
    aux={MOD:second,MRL:library(mat,mats,{})}
    for n,t,d in dst:
        if t==TEX:continue
        if t in main:d=(main if n.endswith(f'/m05a{a:02}d') else aux)[t]
        out.append((n,t,d))
    print(a,len(rows),sum(len(m[-1])//3 for m in rows),'triangles',len(names),'textures',flush=True)
    return pack(out)
if __name__=='__main__':
    import sys
    z=zipfile.ZipFile(sys.argv[1])
    for i in map(int,sys.argv[2:]):
        Path(f'scratch/sp/a{i:02}.arc').write_bytes(scene(i,lambda n:z.read(ROOT+NX+n)))
