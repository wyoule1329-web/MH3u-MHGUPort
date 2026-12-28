"""Tundra v12. Only the user-supplied v11 map and MH3U reference are inputs."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from struct import pack,unpack_from as u,pack_into
from hashlib import sha256
import re,zlib,sys
import numpy as np
import tunnel,sbc
MAP='romfs/nativeNX/loc/arc/stage/map_com/m38.arc'
PATCH='Tundra-Transitions-v11-to-v12.zip'
RESTORE='Restore-Tundra-v11.zip'
BEFORE='f0b87b77eb99221f667f5267a1e852b1b58f10101339f28e233f376c2094958f'
MH3U='5ebeed721dd28ede6762430502fca1ee8a547f12fa9fbb2ed2d15f7ebaf56044'
SIS=0x065375d5
def sha(data):return sha256(data).hexdigest()
def get_map(p):
    p=Path(p)
    if p.is_dir():p/=MAP
    if p.suffix.lower()=='.zip':
        with ZipFile(p) as z:
            k,=[k for k in z.namelist() if k==MAP or k.endswith('/'+MAP)]
            return z.read(k)
    return p.read_bytes()
def source(p):
    p=Path(p)
    if p.suffix.lower()=='.wua':
        from wua import Archive
        a=Archive(str(p))
        raw=a.read(next(k for k in a.files if k.endswith('/MH3G_Cafe_US.rpx')))
    else:raw=p.read_bytes()
    assert raw[:4]==b'\x7fELF'
    for i in range(u('>H',raw,48)[0]):
        _,typ,flags,va,o,n,*_=u('>10I',raw,u('>I',raw,32)[0]+40*i)
        if typ!=1 or va!=0x1010a000:continue
        data=raw[o:o+n]
        if flags&0x08000000:data=zlib.decompress(data[4:])
        if sha(data)!=MH3U:raise ValueError('Use the matching US MH3U reference.')
        def routes(off):
            found={}
            for area in range(10):
                at=u('>I',data,off+4*area)[0]-va
                assert 0<=at<len(data)
                while data[at]!=255:
                    dest,variant,flags,x,y,z,r,h,a,b,c,X,Y,Z,yaw=u('>BBH11fI',data,at)
                    assert variant==flags==a==b==c==0 and 0<=dest<10 and dest!=area and 0<=yaw<65536
                    assert (area,dest) not in found
                    found[area,dest]=(x,y,z,r,h,X,Y,Z,yaw)
                    at+=52
            return found
        # Offsets in the .data segment. The two stage banks must agree.
        day=routes(0xfae828-0xeee360);night=routes(0xfaf698-0xeee360)
        assert day==night and len(day)==28 and all((v,k)in day for k,v in day)
        return day
    raise ValueError('Expected the MH3U Wii U US RPX or WUA.')
def entries(blob):
    assert u('<4sHH',blob,0)==(b'ARC\0',17,537)
    for i in range(537):
        k,t,n,size,p=u('<64s4I',blob,12+80*i)
        name=k.split(b'\0')[0].decode('ascii')
        data=zlib.decompress(blob[p:p+n])
        assert len(data)==size&0x1fffffff
        yield name,t,data
def geometry(raw):
    s=sbc.parse(raw)
    xyz=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
    idx=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9].astype(int)
    for part in s['parts']:
        _,_,start,size,base,n=part['pairs']
        assert idx[start:start+size].max()<n
        idx[start:start+size]+=base
    return xyz[idx].astype(float)
def collision(records):
    return {(int(m[1]),m[2]):geometry(data)for k,t,data in records
            if t==sbc.T_SBC and (m:=re.search(r'a(\d\d)d-a-([gw])00$',k))}
def floor(ground,point):
    x,y,z=point
    a,b,c=ground.transpose(1,0,2)
    b=b-a;c=c-a
    det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
    with np.errstate(invalid='ignore',divide='ignore'):
        v=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/det
        w=(b[:,0]*(z-a[:,2])-b[:,2]*(x-a[:,0]))/det
        f=a[:,1]+b[:,1]*v+c[:,1]*w
        hit=(v>=-1e-6)&(w>=-1e-6)&(v+w<=1.000001)&(abs(det)>1e-6)
    if not np.any(hit):raise ValueError('No floor at the selected position')
    return float(min(f[hit],key=lambda h:abs(h-y)))
def positions(data):
    assert data[:8]==pack('<4sI',b'SIS\0',6)
    p=24
    for size in (28,28,20,24):
        n=u('<I',data,p)[0];p+=4
        yield range(p,p+size*n,size)
        p+=size*n
    assert p==len(data)
def patch_room(data,i,src,terrain):
    out=bytearray(data)
    _,exits,arrivals,_=positions(data)
    for p in exits:
        assert data[p+16]==0
        row=src[i,data[p+17]]
        pack_into('<3f',out,p+4,*row[:3])
        pack_into('<ff',out,p+20,*row[3:5])
    for p in arrivals:
        j=data[p+17]
        if j==255:
            assert i==0
            continue
        x,y,z,angle=src[j,i][5:]
        h=floor(terrain,(x,y,z))
        assert abs(h-y)<10
        # Keep the port's 5-unit clearance above its converted floor.
        pack_into('<3f',out,p+4,x,h+5,z)
        pack_into('<H',out,p+18,angle)
    return bytes(out)
def patch(old,src):
    if sha(old)!=BEFORE:raise ValueError('Expected the unchanged v11 Tundra archive.')
    records=list(entries(old))
    meshes=collision(records)
    assert len(meshes)==20
    start=u('<I',old,88)[0]
    cursor=start
    out=bytearray(old[:start])
    changes=0
    for i,(name,t,d) in enumerate(records):
        p=12+80*i
        n,size,at=u('<III',old,p+68)
        assert at==cursor
        cursor+=n
        payload=old[at:cursor]
        if t==SIS or name.endswith('a05d-a-w00'):
            if t==SIS:
                a=int(re.search(r'a(\d\d)d-info$',name)[1])
                d=patch_room(d,a,src,meshes[a,'g'])
            else:
                assert t==sbc.T_SBC
                d=tunnel.tunnel(d,src[7,5][5:8],src[5,7][:3])
            changes+=1
            payload=zlib.compress(d,9)
            pack_into('<II',out,p+68,len(payload),size&0xe0000000|len(d))
        pack_into('<I',out,p+76,len(out))
        out.extend(payload)
    assert cursor==len(old) and changes==11
    return bytes(out)
def save(dest,data):
    info=ZipInfo(MAP,(2026,12,28,0,0,0))
    info.external_attr=0o100644<<16
    with ZipFile(dest,'w') as z:z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(dest) as z:
        assert z.namelist()==[MAP] and z.testzip() is None and z.read(MAP)==data
    print(sha(dest.read_bytes()),dest.name)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    if len(sys.argv)!=4:raise SystemExit('python build12.py MERGED_V11 MH3U_US.wua OUTPUT_DIRECTORY')
    folder=Path(sys.argv[3]);folder.mkdir(exist_ok=True,parents=True)
    old=get_map(sys.argv[1]);src=source(sys.argv[2])
    new=patch(old,src)
    pairs=list(zip(entries(old),entries(new),strict=True))
    assert all(x[:2]==y[:2]for x,y in pairs)
    assert sum(x!=y for x,y in pairs)==11
    save(folder/PATCH,new)
    save(folder/RESTORE,old)
