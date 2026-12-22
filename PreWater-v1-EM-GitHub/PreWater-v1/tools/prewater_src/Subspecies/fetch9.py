import sys
sys.path.append('scratch')
from remote import *
import zlib,struct
idx=json.load(open('sources/3.index.json'))
def obtain(n):
 dst=Path('scratch/gu/nativeNX')/n
 path='romfs/nativeNX/'+n
 size,crc,o,cs=idx[path]
 if dst.exists():
  assert zlib.crc32(dst.read_bytes())==crc
  return
 a=Remote(3).fetch(o,o+cs+1024)
 p=30+sum(struct.unpack_from('<HH',a,26));d=zlib.decompress(a[p:p+cs],-15)
 assert len(d)==size and zlib.crc32(d)==crc
 dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(d);print(dst,len(d))
if __name__=='__main__':
 for k in sys.argv[1:]:obtain(k)
