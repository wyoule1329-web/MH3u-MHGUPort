import io,zipfile,requests,json,time
from pathlib import Path
sources=json.load(open('sources/drive.json'))
class Remote(io.RawIOBase):
 def __init__(self,i):
  self.n=i
  self.meta=sources[i]
  self.size=self.meta['size']
  self.pos=0
  self.session=requests.Session()
  self.cache={}
 def seekable(self): return True
 def tell(self): return self.pos
 def seek(self,offset,whence=0):
  p=[0,self.pos,self.size][whence]+offset
  if p<0:raise OSError()
  self.pos=p
  return p
 def fetch(self,s,e):
  for attempt in range(4):
   try:
    r=self.session.get('https://drive.usercontent.google.com/download',params={'id':self.meta['id'],'export':'download','confirm':'t'},headers={'Range':f'bytes={s}-{e-1}'},timeout=60,stream=True)
    if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {s}-{e-1}/{self.size}':raise RuntimeError((r.status_code,r.headers.get('Content-Range'),s,e,next(r.iter_content(120))))
    data=r.content
    if len(data)!=e-s:raise ValueError(len(data))
    return data
   except Exception:
    if attempt==3:raise
    time.sleep(1)
 def read(self,n=-1):
  if n<0:n=self.size-self.pos
  n=min(n,self.size-self.pos)
  if n<=0:return b''
  s=self.pos;e=s+n
  for a,data in self.cache.items():
   if a<=s and a+len(data)>=e:
    self.pos=e
    return data[s-a:e-a]
  a=max(0,s-65536) if e==self.size else s
  data=self.fetch(a,min(self.size,max(e,a+65536)))
  self.cache[a]=data
  self.pos=e
  return data[s-a:e-a]
def index(i):
 r=Remote(i)
 with zipfile.ZipFile(r) as z:
  print(i,len(z.infolist()),z.start_dir, z.namelist()[:4])
  with open(f'sources/{i}.index.json','w') as f:json.dump({x.filename:[x.file_size,x.CRC,x.header_offset,x.compress_size] for x in z.infolist()},f)
  with open(f'scratch/{i}.tail','wb') as f:r.seek(z.start_dir);f.write(r.read())
if __name__=='__main__':
 import sys
 for i in sys.argv[1:]:index(int(i))
