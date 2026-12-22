"""Rebuild camp-only changes for the merged V4 mod. Run in the project root."""
from layout import *
from measure import corridor
from hashlib import sha256
import io,os
OUT=Path('CampReturns-V5.zip')
BACK=Path('CampReturns-RestoreV4.zip')
def angle(i):
    # The Tundra bed apron clips the full-width route at the original 110 deg.
    return round(65536*100/360) if i==38 else reference(i)[3]
def position(s):
    x,_,z,_=s.ref
    h=s.floor(np.array([x,z]))
    assert abs(h-s.ref[1])<50
    return x,float(h)+5,z,angle(s.i)
def ffpos(d):
    at=24
    for size in [28,28]:at+=4+size*f.u(d,at)
    offsets=[at+4+20*j for j in range(f.u(d,at))]
    off,=[k for k in offsets if d[k+16:k+18]==b'\0\xff']
    return off
def fix(s):
    # Match the reference transform and the source-FF camp arrival. Preserve
    # the normal room-to-camp arrivals, all interactables and both gate arrays.
    b=bytearray(s.sis)
    x,y,z,yaw=position(s)
    off=ffpos(b)
    struct.pack_into('<3f',b,8,x,y-5,z)
    struct.pack_into('<H',b,22,yaw)
    struct.pack_into('<3f',b,off+4,x,y,z)
    struct.pack_into('<H',b,off+18,yaw)
    return bytes(b)
def replace_sis(data,src,dst):
    # Avoid recompression of the other GU resources and retain entry flags.
    count=f.h(data,6)
    offset=f.u(data,12+76)
    buf=bytearray(data[:offset])
    assert data[:6]==b'ARC\0\x11\0'
    changed=[]
    for j in range(count):
        at=12+80*j
        n,t,size,flags,start=struct.unpack_from('<64s4I',data,at)
        name=n.split(b'\0')[0].decode()
        assert start==offset
        item=data[start:start+size]
        offset+=size
        if t==0x65375d5 and 'a00d' in name:
            assert zlib.decompress(item)==src and len(src)==len(dst)==(flags&0x1fffffff)
            item=zlib.compress(dst,6)
            changed.append(name)
        struct.pack_into('<I',buf,at+68,len(item))
        struct.pack_into('<I',buf,at+76,len(buf))
        buf+=item
    assert offset==len(data) and len(changed)==1
    return bytes(buf)
def shipzip(target,items):
    with zipfile.ZipFile(target,'w',compression=8,compresslevel=6) as out:
        for i,buf in items.items():
            entry=zipfile.ZipInfo(ROOT+path(i),date_time=(2026,12,21,0,0,0))
            entry.compress_type=8;entry.external_attr=0o100644<<16
            out.writestr(entry,buf)
    target.chmod(0o644)
    with zipfile.ZipFile(target) as zf:
        assert zf.testzip() is None
        assert zf.namelist()==[ROOT+path(i) for i in items]
        for i,buf in items.items():assert zf.read(ROOT+path(i))==buf
    print(target,target.stat().st_size,sha256(target.read_bytes()).hexdigest(),flush=True)
def build():
    base={i:v4(path(i))for i in MAPS}
    new={}
    for i,src in base.items():
        s=Site(i)
        new[i]=replace_sis(src,s.sis,fix(s))
        print(s.name,'original',s.ff,'MH3U in port space',tuple(map(float,s.ref)),'new',tuple(map(float,position(s))))
    shipzip(OUT,new)
    shipzip(BACK,base)
if __name__=='__main__':build()
