from remote import *
import concurrent.futures,os,sys,hashlib
def download(i):
 r=Remote(i);name=Path('sources')/r.meta['title']
 if name.exists():return
 part=name.with_suffix('.part')
 size=16*1024**2
 with part.open('wb') as f:
  def get(s):
   buf=Remote(i).fetch(s,min(s+size,r.size))
   assert os.pwrite(f.fileno(),buf,s)==len(buf)
  with concurrent.futures.ThreadPoolExecutor(5) as pool:
   for j,_ in enumerate(pool.map(get,range(0,r.size,size))):
    if j%10==0: print(i,j,flush=True)
 with part.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r.meta['sha256_checksum']
 part.rename(name)
 print(i,'verified',flush=True)
for i in sys.argv[1:]:download(int(i))
