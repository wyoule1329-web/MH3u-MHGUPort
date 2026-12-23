from base import *
import mod
import numpy as np
FAN={12:3,13:4,8:1,14:6,15:7}
STEM='shell/em/em037_12_shell00/em037_12_00'
MOD=0x58a15856
def texture(d):
 # Group 16 uses GU's abraded island. Match its palette to Green's
 # group 15 along the length of the tail. Leave the wound cap alone.
 raw=Path(os.environ.get('PW_GU','scratch/gu/nativeNX/arc/enemy/em037_00.arc')).read_bytes()
 gu=next(b for n,t,b in arc(raw) if n.endswith('/mod/em037_00_BM'))
 assert hashlib.sha256(gu).hexdigest().startswith('5456f1fe4e7c')
 stock=tex.decode(gu).astype(float)
 a=tex.decode(d).copy()
 assert a.shape==stock.shape==(1024,1024,4)
 assert a[683:844,564:966,:3].max()==0
 xx=np.arange(564,966)
 ratio=np.array([a[:58,k-34:k+34,:3].mean((0,1))/stock[:58,k-34:k+34,:3].mean((0,1)) for k in np.clip(xx,700,914)])
 rect=np.s_[683:844,564:966,:3]
 # Keep the damaged skin color independent of the surrounding scales.
 patch=stock[rect]
 skin=((patch[:,:,0]-patch[:,:,2])/32).clip(0,1)[:,:,None]
 a[rect]=np.clip(patch*(skin+(1-skin)*ratio.clip(.46,1.85)),[13,11,9],255)
 enc=encode(d,a)
 hdr=tex.parse(d)
 fmt=tex.FMT_GU[hdr['fmt']]
 w,h,bpp,bh,off,size=tex.gu_layout(1024,1024,hdr['mips'],fmt)[0]
 start=len(d)-len(hdr['data'])
 assert off==0 and fmt in ('bc1','bc3')
 old=tex.deswizzle(hdr['data'][:size],w,h,bpp,bh).copy()
 new=tex.deswizzle(enc[start:start+size],w,h,bpp,bh)
 old[170:211,141:242]=new[170:211,141:242]
 return d[:start]+tex.swizzle(old,bpp,bh)+enc[start+size:]

def test_tail(rows,b,a):
    original,new=tex.decode(b),tex.decode(a)
    outside=np.ones(new.shape[:2],bool)
    outside[680:844,564:968]=False
    assert np.array_equal(new[outside],original[outside])
    assert np.array_equal(new[:,:,3],original[:,:,3])
    g=mod.parse(next(d for n,t,d in rows if t==MOD and n.endswith('/mod/em037_00')))
    x=next(x for x in g['mesh_list'] if x['group']==16 and x['stride']==36)
    off=x['streamOff']+36*x['vertexStart']
    vertices=np.frombuffer(g['vb'],'u1',36*x['numVertices'],off).reshape(-1,36)
    uv=vertices[:,20:24].copy().view('<f2').astype(float)
    idx=np.frombuffer(g['ib'],'<u2',x['numIndices'],2*x['indexStart']).astype(int)-x['vertexStart']
    tri=np.lib.stride_tricks.sliding_window_view(idx,3)
    tri=tri[(tri<len(uv)).all(1)]
    assert len(tri)>6 and tri.min()>=0
    corners=uv[tri]
    v=corners[:,1:]-corners[:,:1]
    corners=corners[abs(np.linalg.det(v))>1e-8]
    sample=np.concatenate([q[0]*i/10+q[1]*j/10+q[2]*(10-i-j)/10 for q in corners
        for i in range(11) for j in range(11-i)],axis=0).reshape(-1,2)
    for k in range(5):
        def luminance(data):
            img=tex.decode(data,k)
            x,y=(sample*img.shape[0]).astype(int).T
            return img[y,x,:3].mean(1)
        before=luminance(b)
        after=luminance(a)
        assert np.mean(after)>55 and (after<8).mean()<.02
        print('Tail group 16, mip',k,'sampled brightness',round(before.mean(),2),'to',round(after.mean(),2))
    print(len(sample),'UV samples per mip. Verified original alpha and undamaged texture.')
def green():
 rows=list(arc(get(GREEN)))
 out=[]
 src={n:b for n,t,b in rows}
 for n,t,b in rows:
  if n.endswith('/mod/em037_00_BM'):
   after=texture(b)
   test_tail(rows,b,after)
   b=after
  if n==STEM and t==0x4aa69872:
   ids=list(re.finditer(rb'em037_12_00_sh(\d{3})',b));assert len(ids)==24
   z=bytearray(b)
   for kind,donor in FAN.items():
    m=ids[kind];assert int(m[1])==donor
    name=STEM+'_sh%03d'%kind
    z[m.start(1):m.end(1)]=('%03d'%kind).encode()
    rec=bytearray(src[STEM+'_sh%03d'%donor])
    assert len(rec)==124 and struct.unpack_from('<4I',rec,8)==(8,9,3,143)
    yaw=struct.unpack_from('<f',rec,56)[0]
    struct.pack_into('<ff',rec,52,6.,(yaw+360)%360-180.)
    struct.pack_into('<3f',rec,88,0.,-28.,0.)
    assert name not in src
    out.append((name,0x496f8f22,bytes(rec)))
   b=bytes(z)
  out.append((n,t,b))
 assert len(out)==len(rows)+5
 raw=pack(out);check=list(arc(raw));assert check==out
 changed=[n for (n,t,d),(k,s,p) in zip(rows,[x for x in check if x[0] in src],strict=True) if (n,t,d)!=(k,s,p)]
 assert len(changed)==2 and STEM in changed and changed[0].endswith('_BM')
 ids=re.findall(rb'em037_12_00_sh(\d{3})',next(b for n,t,b in out if n==STEM and t==0x4aa69872))
 assert list(map(int,ids))==list(range(24))
 assert all(sum(n==STEM+'_sh%03d'%i and t==0x496f8f22 for n,t,b in out)==1 for i in range(24))
 print('Green: 24 quill profiles resolve. Retained 19 existing profiles, original hit data and other families.')
 return raw
if __name__=='__main__':green()
