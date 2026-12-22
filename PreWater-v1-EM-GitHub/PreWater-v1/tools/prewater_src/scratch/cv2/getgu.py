from remote import *
import concurrent.futures,sys
v=json.load(open('sources/3.index.json'))
r=Remote(3)
data=Path("scratch/3.tail").read_bytes()
r.cache[r.size-len(data)]=data
zipf=zipfile.ZipFile(r)
def get(n):
 p=Path('scratch/gu')/n[6:]
 p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists() and p.stat().st_size==v[n][0]:return
 i=zipf.getinfo(n)
 end=next((x.header_offset for x in zipf.infolist() if x.header_offset>i.header_offset),zipf.start_dir)
 s=Remote(3)
 buf=s.fetch(i.header_offset,end)
 import struct,zlib
 offset=30+sum(struct.unpack_from('<HH',buf,26))
 stream=buf[offset:offset+i.compress_size]
 if i.compress_type==8:stream=zlib.decompress(stream,-15)
 assert len(stream)==i.file_size and zlib.crc32(stream)==i.CRC
 p.write_bytes(stream);print(p.name,len(stream),flush=True)
if __name__=='__main__':
 names=[n for n in v if n.endswith('.arc') and any(n.startswith('romfs/nativeNX/'+j) for j in sys.argv[1:])]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(get,names))
