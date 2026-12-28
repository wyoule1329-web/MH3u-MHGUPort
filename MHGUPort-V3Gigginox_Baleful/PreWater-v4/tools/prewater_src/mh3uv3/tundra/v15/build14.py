"""Make an overlay from a merged v13, or a v13 Tundra ZIP and the PreWater base."""
from build13 import MAP,sha,ZipFile,ZipInfo,ZIP_DEFLATED,Path,u,pack_into,sys,zlib
from climb14 import wall7
from surface14 import surface,FIELDS
OUTPUT='Tundra-Terrain-v13-to-v14.zip'
BASE='romfs/nativeNX/arc/stage/m38d/a%02d.arc'
HASH={
 MAP:'d9c869f529a7bed4d9bb68eaca15d353c72237fb0adc2f88da7f956e44a54ac0',
 BASE%0:'16fd79ef6f8a906abf68b491eea8b95611faa99a09511fda4305c3eb6d08a0ec',
 BASE%2:'ecc2b4e0198da89033e971369adc17fb1e096238fa3bd77bbefd43e7939ef4f4',
 BASE%3:'395ac25b8cc0a4e9383b04d4dfaf75c4f05cc0f3bc19ed26f0184121c21ee636',
 BASE%8:'7f03730e17f4558f332ca56943de011cae57d3f0dde42c8f3c3ef4c492bcc07e'}
def load(src,key):
    p=Path(src)
    if p.is_dir():return (p/key).read_bytes()
    with ZipFile(p)as z:
        n,=[k for k in z.namelist() if k==key or k.endswith('/'+key)]
        return z.read(n)
def original(prev,base,k):
    data=load(prev if k==MAP else base,k)
    if sha(data)!=HASH[k]:raise ValueError('Unexpected original archive '+k)
    return data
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
def modify(data,k):
    r=rows(data)
    if k==MAP:
        def wall(a):
            j,=[j for j,(n,t,d)in enumerate(r)if n.endswith('a%02dd-a-w00'%a)]
            return j,r[j][2]
        j,base=wall(7)
        changes={j:wall7(base,wall(0)[1])}
    else:changes=surface(int(k[-6:-4]),r)
    out=repack(data,changes)
    assert rows(out)==[(n,t,changes.get(j,d))for j,(n,t,d)in enumerate(r)]
    return out
def build(prev,base,folder,restore=False):
    if not __debug__:raise ValueError('Use Python with assertions on')
    path=Path(folder);path.mkdir(exist_ok=True,parents=True)
    path/= 'Restore-Tundra-v13.zip' if restore else OUTPUT
    if path.resolve() in (Path(prev).resolve(),Path(base).resolve()):raise ValueError('Output conflicts with input')
    with ZipFile(path,'w') as dst:
        for k in HASH:
            data=original(prev,base,k)
            d=data if restore else modify(data,k)
            key=ZipInfo(k,(2026,12,28,0,0,0));key.external_attr=0o100644<<16
            dst.writestr(key,d,compress_type=ZIP_DEFLATED,compresslevel=9)
            print(k,len(d),sha(d))
    with ZipFile(path) as z:
        assert z.testzip() is None and z.namelist()==list(HASH)
    print(path.name,sha(path.read_bytes()))
if __name__=='__main__':
    if len(sys.argv) not in (4,5):sys.exit('python build14.py V13 BASE OUTPUT_FOLDER [--restore]')
    build(*sys.argv[1:4],restore=sys.argv[4:]==['--restore'])
