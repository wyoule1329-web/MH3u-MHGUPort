import struct,zlib
import numpy as np
import port,tex,sbc
from port import NX
MOD=0x58a15856
MRL=0x2749c8a8
TEX=0x241f5deb
namehash=lambda name:zlib.crc32(name.encode('ascii'))^0xffffffff
def source(rows,kind):return next(b for n,t,b in rows if t==kind)
def encode_mesh(p,n,uv,col):
    a=np.zeros((len(p),24),'u1')
    a[:,:12]=p.astype('<f4').view('u1').reshape(-1,12)
    n/=np.maximum(1,np.linalg.norm(n,axis=1,keepdims=True))
    q=np.rint((n+1)*511.5).astype('<u4')
    packed=q[:,0]|(q[:,1]<<10)|(q[:,2]<<20)|np.uint32(3<<30)
    a[:,12:16]=packed.view('u1').reshape(-1,4)
    uv[:,1]=1-uv[:,1]
    a[:,16:20]=uv.astype('<f2').view('u1').reshape(-1,4)
    a[:,20:]=col
    return a.tobytes()

def bounds(p):
    lo,hi=p.min(0),p.max(0)
    c=(lo+hi)*.5
    return struct.pack('<12f',*c,np.linalg.norm(hi-lo)*.5,*lo,0,*hi,0)
def envelope(p):
    lo,hi=p.min(0),p.max(0)
    return bytes(16)+bounds(p)+struct.pack('<20f',1,0,0,0,0,1,0,0,0,0,1,0,*((hi+lo)*.5),1,*((hi-lo)*.5),0)
def model(rows,donor):
    vb=bytearray();ib=bytearray();descs=[];env=[];mats={}
    nv=ni=0
    for sky,name,path,blend,p,n,uv,col,idx in rows:
        mi=mats.setdefault((name,path,blend),len(mats))
        num=len(p)
        assert nv+num<65535
        tri=idx.reshape(-1,3)
        inds=np.full((len(tri),4),0xffff,'<u2')
        inds[:,:3]=tri+nv
        # GU uses restarted strips; a restart after each independent
        # triangle also prevents seams between adjacent Cafe lists.
        vb.extend(encode_mesh(p,n,uv,col))
        ib.extend(inds.tobytes())
        env.append(envelope(p))
        # Use the stock m08d alpha groups for the magma passes.
        alpha={'XfB_Coastal_vein':4,'XfB_Coastal_fall':5}.get(name,6 if blend else 0)
        descs.append(struct.pack('<HHIIIIIIIIBBHHHI',0xe5c5,num,0xff000000|(mi<<12),
                    0x04180001|(alpha<<8),nv,0,0x207d603b,ni,inds.size-1,0,0,1,len(descs)+1,nv,nv+num-1,0))
        nv+=num;ni+=inds.size
    nm=len(descs)
    names=b''.join(struct.pack('<128s',key[0].encode()) for key in mats)
    ball=bounds(np.concatenate([x[4] for x in rows]))
    groups=donor[132:148]+ball[:16]
    om=132+len(groups);ox=om+len(names);ov=ox+192*nm;oi=ov+len(vb)
    hdr=struct.pack('<4s4H13I',b'MOD\0',212,0,nm,len(mats),nv,ni,ni//4,len(vb),0,1,0,132,om,ox,ov,oi,oi+len(ib))
    hdr+=ball+donor[112:128]+struct.pack('<I',nm)
    assert len(hdr)==132
    d=hdr+groups+names+b''.join(descs)+b''.join(env)+vb+ib+bytes(4)
    assert len(d)==oi+len(ib)+4
    return d,list(mats)

def library(gu,mats,durations):
    mo=struct.unpack_from('<I',gu,24)[0]
    paths=list(dict.fromkeys(p for _,p,_ in mats))
    texrows=b''.join(struct.pack('<3I64s',TEX,0,0,p.replace('/','\\').encode()) for p in paths)
    out=struct.pack('<4s6I',b'MRL\0',34,len(mats),len(paths),0xb2d34c60,28,28+len(texrows))+texrows
    entries=bytearray();blocks=bytearray()
    tail=bytearray()
    end=len(out)+860*len(mats)
    for name,path,blend in mats:
        fog='GSM_HQ' in path and namehash(name) in durations
        donor=9 if fog else (2 if blend else 0)
        w=list(struct.unpack_from('<15I',gu,mo+60*donor))
        if blend:
            # GU BSBlendAlpha. The old additive donor brightened the
            # rectangle behind the entire card, even in dark areas.
            assert w[3]==0xd3b1d18e
            w[3]=0x23baf188
        assert w[2]==800 and w[12]==(92 if fog else 0)
        b=bytearray(gu[w[13]:w[13]+w[2]])
        assert b[120]&15==3
        struct.pack_into('<I',b,124,1+paths.index(path))
        w[1]=namehash(name)
        w[13]=len(out)+60*len(mats)+len(blocks)
        if fog:
            # GU's own animated cloud material. Keep the original
            # period of each Cafe mist layer and loop one UV tile.
            anim=bytearray(gu[w[14]:w[14]+w[12]])
            for offset in (8,68):
                assert struct.unpack_from('<I',anim,offset)[0]==1500
                struct.pack_into('<I',anim,offset,durations[namehash(name)])
            tail.extend(bytes(-(end+len(tail))%16))
            w[14]=end+len(tail)
            tail.extend(anim)
        else:w[14]=0
        entries+=struct.pack('<15I',*w)
        blocks.extend(b)
    return out+entries+blocks+tail

