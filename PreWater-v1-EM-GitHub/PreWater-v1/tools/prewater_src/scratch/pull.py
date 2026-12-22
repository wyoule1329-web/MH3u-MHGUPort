from remote import *
from diff import *
import concurrent.futures,threading,sys
def pull(i,paths,out):
 d=Path(out)
 r=Remote(i)
 tail=Path(f'scratch/{i}.tail').read_bytes()
 r.cache[r.size-len(tail)]=tail
 z=zipfile.ZipFile(r)
 files=sorted([x for x in z.infolist() if x.filename.split('/',1)[-1] in paths],key=lambda x:x.header_offset)
 batches=[]
 for x in files:
  start=x.header_offset;end=start+30+len(x.filename.encode())+x.compress_size+1024
  if not batches or start>batches[-1][1]+240000 or end-batches[-1][0]>24000000:batches.append([start,end,[x]])
  else:batches[-1][1]=end;batches[-1][2].append(x)
 def run(batch):
  start,end,entries=batch
  stream=Remote(i);stream.cache[r.size-len(tail)]=tail
  stream.cache[start]=stream.fetch(start,min(end,r.size))
  with zipfile.ZipFile(stream) as src:
   for x in entries:
    path=d/x.filename.split('/',1)[1]
    assert path.resolve().is_relative_to(d.resolve())
    path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(src.read(x.filename))
  print('ok',len(entries),entries[0].filename,flush=True)
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(run,batches))
if __name__=='__main__':pull(0,add+mod+['mod.json','romfs/nativeNX/mhgu_de/CREDITS.md'],'current')
