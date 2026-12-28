"""Update a verified v15 Tundra ZIP or merged mod. Enable Python assertions."""
from terrain16 import edit
from inputs import HASH
from formats import *
import sys
OUTPUT='Tundra-Snow-and-Caves-v15-to-v16.zip'
RESTORE='Restore-Tundra-Rooms-v15.zip'
def original(src,i):
    data=load(src,BASE%i if i>=0 else MAP)
    if sha(data)!=HASH[i]:raise ValueError('Unexpected v15 input for '+str(i))
    return data
def build(src,dest,restore=False):
    if not __debug__:raise ValueError('Enable assertions')
    folder=Path(dest);folder.mkdir(exist_ok=True,parents=True)
    dest=folder/(RESTORE if restore else OUTPUT)
    if dest.resolve()==Path(src).resolve():raise ValueError('Input conflict')
    original(src,-1)
    inputs=[original(src,i)for i in range(10)]
    with ZipFile(dest,'w')as dst:
        for i,data in enumerate(inputs):
            content=data if restore else edit(i,data)
            info=ZipInfo(BASE%i,(2026,12,28,0,0,0));info.external_attr=0o100644<<16
            dst.writestr(info,content,compress_type=ZIP_DEFLATED,compresslevel=9)
            print(i,len(content),sha(content))
    with ZipFile(dest)as z:
        assert z.testzip()is None
        assert z.namelist()==[BASE%i for i in range(10)]
    print(dest,sha(dest.read_bytes()))
if __name__=='__main__':
    if len(sys.argv)not in (3,4)or len(sys.argv)==4 and sys.argv[3]!='--restore':sys.exit('python build16.py V15 DEST [--restore]')
    build(*sys.argv[1:3],restore=len(sys.argv)==4)
