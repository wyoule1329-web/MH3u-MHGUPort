"""Build the Tundra overlay from verified v14 input archives."""
from build14 import MAP,BASE,load,sha,rows,repack,Path,ZipFile,ZipInfo,ZIP_DEFLATED,sys,FIELDS
from build13 import geometry
from drop15 import mapedit
from terrain15 import surface
OUTPUT='Tundra-Terrain-v14-to-v15.zip'
HASH={
    -1:'33389c583b25383559eb6b02299cbb15305cf09c3b8f6348979082ca64f272f1',
    0:'7d8a6122cbeae5a000889505f48df0d2ae310c77fb7d982297ff5ef99a335c00',
    1:'98f17e65dcb54f3c09f9b5e9f70612e6f8b0793871db968ae8479e2791ee4e0e',
    2:'59bd1476d972dff90e91b9b5faf856169cfbc89c532bee42ffe00e9e7e9d30db',
    3:'12da116af225fc4758044c0c303a99e7463d43100a2206383018e180cd95b5f6',
    4:'a9febb3a8d0157a637eb3c3062aaba9dbe2d0cb39dbce28759800c2d6d79e846',
    5:'a672ebc4ba20632a37eca5328ae9abdc1ceff729ccb94ab43b9f84f61c6c4cb1',
    6:'fd2410ab3997472cde6bf25150ec0d3a13cb2673a96cae6e3dafa84ce4d6c18e',
    7:'c70f31685e8b600dbd853a559ca5985f1ff9cc497ee762eab36c9664c4f60023',
    8:'73cfb3c80461d4f947452cd89cc1fdd819543d282ad0ba963599ad6dda461587',
    9:'508ff787662c2f17fa758bfed6266cd139749c3e971fbee180d5472a88e5cb51',
}
def key(i):return MAP if i<0 else BASE%i
def original(prev,base,i):
    d=load(prev if i in FIELDS or i==-1 else base,key(i))
    if sha(d)!=HASH[i]:raise ValueError('Unexpected v14 input '+key(i))
    return d
def modify(i,data,stage):
    r=rows(data)
    if i<0:changes=mapedit(r)
    else:
        g,=[v for n,t,v in stage if n.endswith('a%02dd-a-g00'%i)]
        changes=surface(i,r,geometry(g))
    out=repack(data,changes)
    assert rows(out)==[(n,t,changes.get(j,d)) for j,(n,t,d)in enumerate(r)]
    return out
def build(prev,base,dest,restore=False):
    if not __debug__:raise RuntimeError('Enable assertions')
    path=Path(dest);path.mkdir(exist_ok=True,parents=True)
    path/= 'Restore-Tundra-v14.zip' if restore else OUTPUT
    if path.resolve() in (Path(prev).resolve(),Path(base).resolve()):raise ValueError('Input conflict')
    stage=rows(original(prev,base,-1))
    with ZipFile(path,'w')as dst:
        for i in HASH:
            src=original(prev,base,i)
            out=src if restore else modify(i,src,stage)
            info=ZipInfo(key(i),(2026,12,28,0,0,0));info.external_attr=0o100644<<16
            dst.writestr(info,out,compress_type=ZIP_DEFLATED,compresslevel=9)
            print(key(i),len(out),sha(out))
    with ZipFile(path)as z:
        assert z.testzip() is None and z.namelist()==list(map(key,HASH))
    print(path.name,sha(path.read_bytes()))
if __name__=='__main__':
    if len(sys.argv) not in (4,5)or len(sys.argv)==5 and sys.argv[-1]!='--restore':sys.exit('python build15.py V14 BASE OUTPUT_FOLDER [--restore]')
    build(*sys.argv[1:4],restore=sys.argv[4:]==['--restore'])
