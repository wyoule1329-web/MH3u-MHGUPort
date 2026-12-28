"""Gigginox v6. Repair alpha clipping on solid metal and cloth surfaces."""
import hashlib,json,struct,zipfile,zlib,sys
from pathlib import Path
from struct import unpack_from as up, pack_into as put
from arcpack import read
ARCHIVE='Gigginox-and-Baleful-v5-to-v6.zip'
TARGETS=Path(__file__).with_name('targets.json')
MRL=0x2749c8a8
MOD=0x58a15856
TEX=0x241f5deb
FRAG=0x8e54a573
BASE=0x171dd572
DIR=struct.Struct('<64s4I')
def sha(b):return hashlib.sha256(b).hexdigest()
def path(g,n,p):return f'romfs/nativeNX/arc/player/com/{g}/{n}/{p}.arc'
def one(rows,t):
    (data,)=[d for _,kind,d in rows if kind==t]
    return data
def materials(d):
    assert d[:8]==b'MRL\0\x22\0\0\0'
    for i in range(up('<I',d,8)[0]):
        q=up('<I',d,24)[0]+60*i
        w=up('<15I',d,q)
        start=w[13]
        yield q,w,[up('<3I',d,start+j*12)for j in range(w[6]&4095)]
def patch_mrl(d,idx):
    # Replicate the alpha settings of solid GU env materials. Keep each
    # item's own texture slots, specular response, bias and dye materials.
    q,w,r=list(materials(d))[idx]
    assert (w[6]>>21)&255==0 and len(r)==29
    assert w[7]&0xfff000ff==0x8d900000
    assert r[8]==(0x57ddcdc0,0xa826a57e,0x1c76e57d)
    assert r[13]==(0x572dcdc0,FRAG,0x171dd572)
    assert [y for a,y,z in r if a&15==3] in ([1,3,2],[1,4,2])
    b=bytearray(d)
    put('<I',b,q+28,w[7]&~0x0110ff00)
    put('<I',b,w[13]+8*12+4,0x9e8c857f)
    put('<I',b,w[13]+13*12+4,BASE)
    return bytes(b)
def rebuild(data,idx):
    ver,rows=read(data)
    assert ver==17
    new=patch_mrl(one(rows,MRL),idx)
    # Do not re-encode other entries, including textures, models or physics.
    out=bytearray(data[:DIR.unpack_from(data,12)[4]])
    for i,(key,kind,d) in enumerate(rows):
        q=12+i*80
        name,t,n,flags,start=DIR.unpack_from(data,q)
        assert t==kind and start+n<=len(data)
        raw=zlib.compress(new,9) if t==MRL else data[start:start+n]
        DIR.pack_into(out,q,name,t,len(raw),flags,len(out))
        out+=raw
    final=bytes(out)
    assert read(final)==(ver,[(k,t,new if t==MRL else d)for k,t,d in rows])
    return final
def original(src,key):
    if src.is_dir():return (src/key).read_bytes()
    with zipfile.ZipFile(src) as z:return z.read(key)
def build(x,z,folder):
    targets=json.loads(TARGETS.read_text())
    assert len(targets)==14
    out={};report={}
    for k,info in targets.items():
        src=original(x if info['slot']<565 else z,k)
        if sha(src)!=info['sha256']:raise ValueError('Unexpected v5 armor archive '+k)
        dst=rebuild(src,info['material'])
        out[k]=dst
        report[k]={'before':sha(src),'after':sha(dst),'bytes':len(dst)}
    folder.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(folder/ARCHIVE,'w') as f:
        for k,v in sorted(out.items()):
            zi=zipfile.ZipInfo(k,(2026,1,1,0,0,0))
            zi.external_attr=0o100644<<16
            f.writestr(zi,v,zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(folder/ARCHIVE) as f:
        assert f.testzip() is None and sorted(f.namelist())==sorted(out)
        assert all(f.read(k)==d for k,d in out.items())
    (folder/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS Verified',len(out),'apparel archives in',ARCHIVE)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions.')
    if len(sys.argv) not in [2,3]:raise SystemExit('python gear6.py V5_FOLDER   or   python gear6.py X.zip Z.zip')
    build(Path(sys.argv[1]),Path(sys.argv[-1]),Path('dist'))
