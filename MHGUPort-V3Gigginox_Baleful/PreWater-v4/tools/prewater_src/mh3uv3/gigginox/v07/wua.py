from pathlib import Path
import zstandard,struct,functools
class Archive:
 def __init__(self,src):
  self.f=open(src,'rb');self.f.seek(-144,2)
  h=self.f.read()
  sect=list(struct.iter_unpack('>QQ',h[:96]))
  assert len(h)==144 and struct.unpack_from('>Q',h,128)[0]==self.f.tell()
  def part(j):
   off,n=sect[j];self.f.seek(off);return self.f.read(n)
  self.blocks=[]
  for o,*sizes in struct.iter_unpack('>Q16H',part(1)):
   for n in sizes:self.blocks.append((sect[0][0]+o,n+1));o+=n+1
  names=part(2);tree=list(struct.iter_unpack('>4I',part(3)))
  self.files={}
  def walk(j,par):
   name,x,y,z=tree[j]
   path=par
   if j:
    i=name&0x7fffffff
    size=names[i]&127
    if names[i]&128:size+=names[i+1]*128;i+=1
    path+=names[i+1:i+1+size].decode('utf-8')
   if name>>31:self.files[path]=(x+((z&65535)<<32),y+((z>>16)<<32))
   else:
    for i in range(x,x+y):walk(i,path+'/' if j else '')
  walk(0,'')
  self.z=zstandard.ZstdDecompressor()
 @functools.lru_cache(maxsize=100)
 def block(self,k):
  off,n=self.blocks[k]
  self.f.seek(off);v=self.f.read(n)
  if n<65536:v=self.z.decompress(v,max_output_size=65536)
  return v
 def read(self,k,offset=0,length=None):
  a,n=self.files[k]
  if length is None:length=n-offset
  assert 0<=length<=n-offset
  a+=offset
  return b''.join(self.block(i) for i in range(a>>16,(a+length+65535)>>16))[a%65536:a%65536+length]
