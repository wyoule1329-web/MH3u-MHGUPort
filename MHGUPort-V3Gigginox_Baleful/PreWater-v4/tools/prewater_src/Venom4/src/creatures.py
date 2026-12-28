"""MH3U Cafe mesh streams to GU, retaining the installed motion rigs."""
from roads import *
import bone
from mod4u2gu import encode_gu_vertices,envelopes_for
DONORS={45:'em085_02',48:'ems034_00',56:'em047_00'}
def mesh(m):
    b,bb,inv,box,pos=bone.sk(m)
    d,db,di,dbox,dp=bone.sk(DONORS[m])
    if m==45:
        # Start with all 34 Great Jaggi bind transforms. Insert the Baggi
        # motion helper nodes in the order used by its projectile controller.
        gj,jb,ji,jbox,jp=bone.sk('em093_00')
        fixed=bytearray(d)
        for j,tag in enumerate(jb[:,0]):
            k=list(db[:,0]).index(tag)
            assert np.linalg.norm(jp[j]-dp[k])<.02
            o=132+24*len(jb)+64*j
            z=132+24*len(db)+64*k
            fixed[z:z+64]=gj[o:o+64]
        assert set(jb[:,0]).issubset(db[:,0])
        d=bytes(fixed)
    tags=list(map(int,db[:,0]))
    h=struct.unpack_from('>4s4H13I',b)
    ob,og,om,ox,ov,oi=h[-6:]
    pa=ob+152*len(bb)+256
    pal=[]
    while pa+28<=og:
        cnt=struct.unpack_from('>I',b,pa)[0]
        pal.append(np.frombuffer(b,'u1',cnt,pa+4));pa+=28
    # G. Jaggi has two extra frills and no hip helper. Keep the throat
    # anchored to the head and neck, never to the moving ear flaps.
    # The hybrid DOES have the original hip control, the direct parent
    # of the hind legs and tail. Preserve its weights in all three passes.
    if m==45:
        for rig in bb,db:
            for tag in (14,18,140):
                assert rig[rig[list(rig[:,0]).index(tag),1],0]==13
    remap={130:103,131:104} if m==45 else {
        130:3,131:3,5:5,6:6,7:6,8:5,9:6,10:6,11:1,
        12:7,13:8,14:9,15:10,16:11,17:12,18:13,19:14,143:142}
    table=np.array([tags.index(remap.get(i,i))for i in map(int,bb[:,0])])
    # Adjust the inverse skin matrices to the MH3U position box.
    if m==45:
        fixed=bytearray(d)
        for k,tag in enumerate(db[:,0]):
            mat=di[k].copy()
            mat[[0,5,10]]=inv[0,0]
            mat[12:15]=box[:3]-dp[k]
            assert np.allclose(di[k].reshape(4,4)[:3,:3],np.eye(3)*di[0,0],atol=.01)
            struct.pack_into('<16f',fixed,132+88*len(db)+64*k,*mat)
        struct.pack_into('<8f',fixed,80,*box)
        d=bytes(fixed);dbox=box;di=inv
    vb=bytearray();ib=bytearray();env=[];descs=[];nv=0;tri=0
    for i in range(h[3]):
        r=struct.unpack_from('>HHIIIIIIIIBBHHHI',b,ox+48*i)
        group=r[2]>>20
        if group not in ([0,2,4,100] if m==45 else [0,2,100]):continue
        a=np.frombuffer(b,'u1',r[1]*36,ov+r[4]*36+r[5]).reshape(-1,36)
        ix=np.frombuffer(b,'>u2',r[8],oi+2*r[7]).astype(int).reshape(-1,3)-r[4]
        assert ix.min()>=0 and ix.max()<len(a)
        if group==100:
            # Several Wii U shadow batches repeat the entire stream
            # with a different palette. Keep only referenced vertices.
            picked,indices=np.unique(ix.ravel(),return_inverse=True)
            a=a[picked];ix=indices.reshape(-1,3)
        p=a[:,:12].copy().view('>f4')*inv[0,0]+box[:3]
        n=a[:,12:16].copy().view('i1');uv=a[:,16:24].copy().view('>f4')
        tan=a[:,28:32].copy().view('i1')
        w=a[:,[26,27,34,35]].astype(float)
        assert np.all(w.sum(1)>0)
        w/=w.sum(1,keepdims=True)
        ids=a[:,[24,25,32,33]].copy();ids[w==0]=0
        g=pal[r[11]][ids];gb=table[g]
        if m==48:
            scale=.665
            delta=dp[table]-pos*scale
            delta[np.isin(bb[:,0],[5,6,7,8,9,10,130,131,140,141,142,143])]=0
            p=p*scale+(delta[g]*w[:,:,None]).sum(1)
        norm=(p-dbox[:3])/di[0,0]
        assert np.isfinite(norm).all() and abs(norm).max()<=1.0001,(i,norm.min(0),norm.max(0))
        enc,weights=encode_gu_vertices(norm,n,uv,gb,w,tan)
        # P3s uses signed 16-bit components. Some toes extend below
        # the donor box. Encode the signed residual instead of clipping.
        enc[:,:6]=np.round(norm*32767).astype('<i2').view('u1').reshape(-1,6)
        assert ix.min()>=0 and ix.max()<len(p)
        e=envelopes_for(p,gb,w)
        opts=(0x101 if m==45 else 1)|(max(3,weights)<<3)|(28<<16)|(0x44<<24)
        mat=0
        descs.append(struct.pack('<HHIIIIIIIIBBHHHI',0xe4c0 if group==100 else 0xefff,len(p),0xff000000|mat<<12|({2:1,4:11}.get(group,group) if m==45 else (100 if group==100 else 0)),opts,nv,0,0x14d40022,len(ib)//2,4*len(ix)-1,0,0,len(e),len(descs)+1,nv,nv+len(p)-1,0))
        env.extend(e);vb.extend(enc.tobytes())
        ib.extend(np.column_stack((ix+nv,np.full(len(ix),65535))).astype('<u2').tobytes())
        nv+=len(p);tri+=len(ix)
    ox1=mod.parse(d)['offsets']['meshes']
    head=bytearray(d[:ox1]);struct.pack_into('<H',head,8,len(descs))
    if m==45:
        # Use the GU opaque raptor body shader confirmed in the small
        # actor. One material, including eyes and the poison sac.
        mo=f.u(head,44)
        head[mo:]=b'XfB_0__m00_body'.ljust(128,b'\0')
        ox1=len(head)
        struct.pack_into('<H',head,10,1)
        struct.pack_into('<I',head,48,ox1)
        struct.pack_into('<4f',head,64,0.,-120.,-136.,565.)
    struct.pack_into('<4I',head,12,nv,len(ib)//2,tri,len(vb))
    ov1=ox1+48*len(descs)+len(env)*144;oi1=ov1+len(vb)
    struct.pack_into('<III',head,52,ov1,oi1,oi1+len(ib));struct.pack_into('<I',head,128,len(env))
    result=bytes(head)+b''.join(descs+env)+vb+ib+bytes(4)
    assert mod.parse(result)['offsets']['ib']==oi1
    assert d[132:f.u(d,44)]==result[132:f.u(d,44)]
    print(m,'rig',DONORS[m],len(tags),'bones',nv,'vertices',tri,'triangles')
    return result
LUD={841:P,844:R,847:T,470:453,843:Q,846:C,840:U,852:T,849:U,850:P}
def carves(m,d):
    b=bytearray(d)
    if m!=56:
        # Take the body and shiny group layout of the matching GU raptor.
        key='em016_00' if m==45 else 'ems011_00'
        b=bytearray(next(data for n,t,data in mon(key)if n.endswith('hagi_s4_'+key)))
    rem={616:S,619:D,621:F,624:H,627:B,626:F,628:K,623:H,453:453,2129:D,439:K,438:K,**LUD}
    if m==56:rem=LUD
    for off in range(26,len(b),4):
        if b[off] not in (0,255):
            it=f.h(b,off+2)
            struct.pack_into('<H',b,off+2,rem.get(it,it))
    return bytes(b)
def poison(d,rows,stride=32):
    b=bytearray(d)
    for j,strength in rows.items():
        o=16+stride*j
        assert b[o+12] in (1,17,65)
        b[o+12:o+18]=bytes([1,0,0,0,2,0])
        b[o+24]=strength
    return bytes(b)
def zones(m,b):
    # Ten 8-bit fields per hitzone in both games. Preserve the GU collision
    # shapes and part indices. The third raptor shape is an extra head zone.
    src=next(d for n,t,d in mon(m) if n.endswith('/em_status00'))
    start,dst,count={45:(208,140,2),48:(208,140,1),56:(272,142,7)}[m]
    assert src[start+count*10:start+count*10+10]==bytes([100]*10)
    out=bytearray(b)
    assert b[dst:dst+3]=={45:b'??<',48:b'PPU',56:b'(-A'}[m]
    out[dst:dst+10*count]=src[start:start+10*count]
    if m==45:
        assert b[dst+20:dst+23]==b'??<'
        out[dst+20:dst+28]=src[start:start+8]
    return bytes(out)
def creature(m):
    name=DONORS[m]
    path=NX+'arc/enemy/'+name[:-2]+'13.arc'
    src=cafe_tex(next(b for n,t,b in mon(m) if n.endswith(f'em{m:03}_BM')))
    src[:,:,3]=255
    if m==45:
        src[:,:,:3]=(src[:,:,:3]*.69).astype('u1')
    elif m==48:
        src[:,:,:3]=(src[:,:,:3]*np.array([.55,.52,.57])).astype('u1')
        src[:,:,3]=np.clip(cafe_tex(next(b for n,t,b in mon(m) if n.endswith('em048_BM')))[:,:,3],12,80)
    rows=[]
    for n,t,b in mon(name):
        if t==MRL and n.endswith('/'+name) and m!=56:
            b=bytearray(next(data for key,kind,data in mon('ems034_00') if kind==MRL and key.startswith('enemy/')))
            assert len(b)==976 and struct.unpack_from('<4f',b,832)[:3]==(.5,.5,.5)
            struct.pack_into('<4f',b,832,.085,.085,.085,16.)
            b[40:104]=(n.replace('/','\\')+'_BM').encode().ljust(64,b'\0')
            b=bytes(b)
        if t==MOD and n.endswith('/'+name) and m!=56:b=mesh(m)
        if t==TEX and n.endswith(name+'_BM'):
            if m==56:src[:,:,3]=np.asarray(tex.decode(b))[:,:,3]
            assert tex.parse(b)['width']==src.shape[1] or m!=56
            if m==45:b=encode(b,src)
            else:b=encode(b,resize(src,tex.parse(b)['width'],tex.parse(b)['height']))
        if m==45 and n.endswith('_02_BM+A'):
            a=np.repeat(src[:,:,3:],4,axis=2);a[:,:,3]=255
            b=encode(b,a)
        if n.endswith('_dttune'):b=zones(m,b)
        if n.endswith('hagi_s4_'+name):b=carves(m,b)
        if n.endswith(name+'_attackdata'):
            b=poison(b,{45:{4:20},48:{1:12,2:15},56:{12:15,21:35,39:45}}[m])
        if m==45 and n.endswith('_hitdata') and b.startswith(b'HDS\0'):
            assert len(b)==16+56*5
            # Keep projectile timing, flight geometry and contact selectors.
            # Give all five contact variants poison, including the weaker
            # secondary impact which carries five points of damage.
            b=poison(b,{0:30,1:25,2:35,3:35,4:25},56)
        if m==56 and n.endswith('_hitdata') and b.startswith(b'HDS\0'):
            assert len(b)==16+56*f.u(b,8)
            b=poison(b,{j:30 for j in range(f.u(b,8))},56)
        rows.append((n,t,b))
    import saliva
    rows=saliva.decorate(m,rows)
    if m==56:
        import plume
        rows=plume.venomize(rows)
    out=pack(rows)
    assert all(x==y for x,y in zip(arc(out),rows,strict=True))
    print(path,len(out))
    return path,out
if __name__=='__main__':
    for m in DONORS:creature(m)
