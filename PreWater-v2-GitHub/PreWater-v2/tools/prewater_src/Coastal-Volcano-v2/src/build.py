import argparse, hashlib, json, struct, zipfile, zlib
from pathlib import Path
import numpy as np
from PIL import Image
import texture2ddecoder
import arcpack,tex,addrlib,port
from port import NX,ROOT
LANGS=['eng','fre','ger','ita','spa','chT','chS']

def cafe_arc(p):
    buf=p.read_bytes()
    assert buf[:4]==b'\0CRA' and struct.unpack_from('>H',buf,4)[0]==16
    for i in range(struct.unpack_from('>H',buf,6)[0]):
        name,kind,n,size,off=struct.unpack_from('>64sIIII',buf,12+80*i)
        data=buf[off:off+n]
        if n!=size>>3:
            data=zlib.decompress(data)
        assert len(data)==size>>3
        yield name.split(b'\0')[0].decode().replace('\\','/'),kind,data

def cafe_tex(p):
    assert p[:4]==b'\0XET' and p[13] in (11,12)
    hdr=int.from_bytes(p[8:12],'big')
    w,h=(hdr>>13)&8191,hdr&8191
    fmt=0x31 if p[13]==11 else 0x32
    s=addrlib.getSurfaceInfo(fmt,w,h,1,1,4,0,0)
    linear=addrlib.deswizzle(w,h,1,fmt,0,1,s.tileMode,0,s.pitch,s.bpp,0,0,p[16:])
    fn=texture2ddecoder.decode_bc1 if fmt==0x31 else texture2ddecoder.decode_bc3
    pixels=np.frombuffer(fn(linear,w,h),np.uint8).reshape(h,w,4)[:,:,[2,1,0,3]].copy()
    if fmt==0x32:  # GX2 BC2 has four explicit alpha bits per texel
        a=np.frombuffer(linear,np.uint8,count=w*h).reshape(-1,16)[:,:8]
        pixels[:,:,3]=(np.stack([a&15,a>>4],-1)*17).reshape(h//4,w//4,4,4).transpose(0,2,1,3).reshape(h,w)
    return pixels

def resize(arr,w,h):
    return np.array(Image.fromarray(arr).resize((w,h),Image.Resampling.LANCZOS))

def encode(data,arr):
    h=tex.parse(data)
    assert arr.shape==(h['height'],h['width'],4)
    rep=tex.encode_gu(arr,tex.FMT_GU[h['fmt']],h['mips'])
    assert len(rep)==len(data) and tex.parse(rep)['offsets']==h['offsets']
    return data[:20]+rep[20:]

def pack(rows):
    return arcpack.build([(n.replace('/','\\'),t,bytes(b)) for n,t,b in rows],6)

