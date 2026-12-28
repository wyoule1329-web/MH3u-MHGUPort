"""ARC and static stage model readers/writers from the v14 and v15 kits."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from struct import unpack_from as u,pack_into
from hashlib import sha256
import zlib
import numpy as np
import mod
def sha(data):return sha256(data).hexdigest()
BASE='romfs/nativeNX/arc/stage/m38d/a%02d.arc'
MAP='romfs/nativeNX/loc/arc/stage/map_com/m38.arc'
def load(src,key):
    p=Path(src)
    if p.is_dir():return (p/key).read_bytes()
    with ZipFile(p)as z:
        n,=[k for k in z.namelist() if k==key or k.endswith('/'+key)]
        return z.read(n)
def rows(data):
    assert data[:6]==b'ARC\0\x11\0'
    out=[];cursor=u('<I',data,88)[0]
    for j in range(u('<H',data,6)[0]):
        name,t,size,unc,off=u('<64s4I',data,12+80*j)
        assert cursor==off
        dec=zlib.decompress(data[off:off+size])
        assert len(dec)==unc&0x1fffffff
        out.append((name.split(b'\0')[0].decode('ascii'),t,dec))
        cursor+=size
    assert cursor==len(data)
    return out
def repack(data,edits):
    new=bytearray(data[:u('<I',data,88)[0]])
    for j in range(u('<H',data,6)[0]):
        p=80+80*j
        n,size,o=u('<3I',data,p)
        member=data[o:o+n]
        if j in edits:
            member=zlib.compress(edits[j],9)
            size=(size&0xe0000000)|len(edits[j])
        pack_into('<3I',new,p,len(member),size,len(new))
        new.extend(member)
    return bytes(new)
MOD=0x58a15856
MRL=0x2749c8a8
TEX=0x241f5deb
def faces(strip):
    f=np.lib.stride_tricks.sliding_window_view(strip,3).copy()
    f[1::2,:2]=f[1::2,1::-1]
    return f[(f.max(1)!=65535)&np.all(f!=np.roll(f,1,axis=1),axis=1)]
def unpacked(v):
    a=v[:,12:16].copy().view('<u4').astype(np.int64)
    return ((a>>[0,10,20])&1023)/511.5-1
def readmodel(data,library):
    model=mod.parse(data)
    assert model['bones']==0 and model['version']==212
    tag,ver,mm,nt,pkg,to,mo=u('<4s6I',library)
    assert tag==b'MRL\0' and ver==34
    off={u('<I',library,mo+60*j+4)[0]:mo+60*j for j in range(mm)}
    for j,h in enumerate(model['mesh_list']):
        name=model['material_names'][h['material']]
        entry=off[0xffffffff^zlib.crc32(name.encode())]
        w=u('<15I',library,entry)
        assert h['streamOff']==h['indexValueOffset']==0 and h['minV']==h['vertexStart'] and h['stride']==24
        b=h['numVertices']
        v=np.frombuffer(model['vb'],np.uint8,b*24,h['minV']*24).reshape(-1,24).copy()
        ids=np.frombuffer(model['ib'],'<u2',h['numIndices'],h['indexStart']*2).astype(int)
        ids[ids!=65535]-=h['minV']
        ti=next((u('<I',library,p+4)[0] for p in range(w[13],w[13]+12*(w[6]&4095),12)if library[p]&15==3),0)
        tx=bytes(library[to+(ti-1)*76+12:to+ti*76]).split(b'\0')[0].decode('ascii').split('-t-')[-1].split('_BM')[0] if ti else ''
        h.update(v=v,mat=w,entry=entry,tex=tx,ids=ids,tri=faces(ids),pos=v[:,:12].view('<f4'),uv=v[:,16:20].view('<f2'))
        assert np.all((ids==65535)|((ids>=0)&(ids<b)))
    return model
def model_bytes(original,model):
    # Preserve existing mesh order, names, groups, bounds and index strips.
    b=bytearray(original[:model['offsets']['vb']])
    vb=[];ib=[];nv=ni=0
    for j,h in enumerate(model['mesh_list']):
        v=h['v'];ids=h['ids'].copy();ids[ids!=65535]+=nv
        assert 0<len(v) and nv+len(v)<65535
        at=model['offsets']['meshes']+48*j
        pack_into('<H',b,at+2,len(v))
        pack_into('<I',b,at+12,nv)
        pack_into('<II',b,at+24,ni,len(ids))
        pack_into('<HH',b,at+40,nv,nv+len(v)-1)
        vb.append(v.tobytes());ib.append(ids.astype('<u2').tobytes()+b'\xff\xff')
        nv+=len(v);ni+=len(ids)+1
        bits=u('<I',b,at+4)[0]
        pack_into('<I',b,at+4,(bits&0xff000fff)|(h['material']<<12))
        if h.get('expand'):
            r=h['expand']
            off=model['envelopes_off']+144*j
            bounds=np.frombuffer(b,'<f4',36,off)
            bounds[7]+=r
            bounds[8:11]-=r
            bounds[12:15]+=r
            bounds[32:35]+=r
    assert ni<65535
    pack_into('<III',b,12,nv,ni,sum(len(faces(h['ids'])) for h in model['mesh_list']))
    pack_into('<I',b,24,24*nv)
    pack_into('<II',b,56,len(b)+nv*24,len(b)+nv*24+ni*2)
    return bytes(b)+b''.join(vb)+b''.join(ib)+original[model['dataEnd']:]
