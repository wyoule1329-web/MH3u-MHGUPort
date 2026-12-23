from pathlib import Path
import zlib,struct
root=Path("current/romfs/nativeNX")
for p in sorted((root/'loc/arc/quest').glob('*.arc')):
 data=p.read_bytes()
 print(p.stem,end=' ')
 refs={}
 for i in range(struct.unpack_from('<H',data,6)[0]):
  name,t,s,u,o=struct.unpack_from('<64sIIII',data,12+80*i)
  name=name.split(b'\0')[0].decode().replace('\\','/')
  refs[t,name.split('/')[-1]]=zlib.decompress(data[o:o+s])
  if not name.startswith('quest/'):
   ext='.qdl' if '/questLink/' in name else '.ext' if name.startswith('loc/') else '.gmd'
   if refs[t,name.split('/')[-1]]!=(root/(name+ext)).read_bytes(): print('mismatch',name)
 b=(root/('loc/quest/questLink/questLink_'+p.stem[1:]+'.qdl')).read_bytes()
 for o in range(8,len(b),20):
  t,n=struct.unpack_from('<I16s',b,o)
  n=n.split(b'\0')[0].decode()
  if o==288:n='questPlus_'+n
  if (t,n) not in refs:print('unlinked',n)
 print(len(refs))
