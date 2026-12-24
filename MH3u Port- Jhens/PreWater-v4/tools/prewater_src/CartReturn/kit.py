from return5 import *
import json,local_builder
from pathlib import Path
c=Path('CartReturn')
meta={}
with zipfile.ZipFile(OUT)as new,zipfile.ZipFile(BACK)as old:
 for key in new.namelist():
  data=new.read(key)
  header,=[12+80*i for i in range(f.h(data,6)) if f.u(data,12+80*i+64)==0x65375d5 and b'a00d-info'in data[12+80*i:12+80*i+64]]
  size,_,pos=struct.unpack_from('<3I',data,header+68)
  meta[key[len(ROOT):]]=dict(input=sha256(old.read(key)).hexdigest(),output=sha256(data).hexdigest(),index=header,blob=data[pos:pos+size].hex())
 (c/'camp_changes.json').write_text(json.dumps(meta,indent=1))
 class Source:
  def __truediv__(self,key):self.key=ROOT+key;return self
  def read_bytes(self):return old.read(self.key)
 z=io.BytesIO()
 local_builder.make(Source(),json.loads((c/'camp_changes.json').read_text()),z)
 with zipfile.ZipFile(z)as check:
  assert new.namelist()==check.namelist() and all(new.read(n)==check.read(n)for n in new.namelist())
print('Offline builder matches all four released files.')
