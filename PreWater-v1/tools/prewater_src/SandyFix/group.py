from now import *
from fetch9 import Remote,idx
dest=Path('SandyFix/gu-order.bin')
if not dest.exists():
 path='romfs/nativeNX/loc/arc/village/common.arc'
 size,crc,o,cs=idx[path]
 a=Remote(3).fetch(o,o+cs+1024)
 p=30+sum(struct.unpack_from('<HH',a,26));d=zlib.decompress(a[p:p+cs],-15)
 assert len(d)==size and zlib.crc32(d)==crc
 g,=[b for n,t,b in arc(d) if n.endswith('quest_group')]
 dest.write_bytes(g)
g=dest.read_bytes()
order={f.u(g,8+7*i):g[12+7*i]for i in range(f.u(g,4))}
if __name__=='__main__':print(len(order),[i for i in order if 11101<=i<=11499][:22])
