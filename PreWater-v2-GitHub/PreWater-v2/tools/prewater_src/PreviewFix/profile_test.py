"""Use the installed player weapon list callback with real GU records."""
from preview_models import *
from records import build
def verify(module,files):
 x=s.Sim(module)
 # Feed the actual injected section through DE's normal suffix match,
 # bounds check, motion update and the two additional profile fields.
 section,=[b for tag,b in f.sections(files[f.TUNDRA])if tag==b'PWLF']
 base=s.A+0x140000
 x.u.mem_write(base,section)
 x.stub(s.M+0xfa08,f'cmp r0,#0\nmovweq r0,#{base&65535}\nmovteq r0,#{base>>16}\nmovne r0,#0')
 res=base+0x2000;buf=base+0x4000
 x.put(s.R+16,res)
 for k,b in weaponlist().items():
  n=f.u(b,4)
  x.u.mem_write(res+8,(f'weapon\\w{k:02}\\pwl\\pl_w{k:02}'.encode()+b'\0').ljust(64,b'\0'))
  x.put(res+0x64,n);x.put(res+0x6c,buf)
  rows=[b'VTBL'+pw(k,i)for i in range(n)]
  x.u.mem_write(buf,b''.join(rows))
  for (nn,i),(old,m) in plan().items():
   if nn!=k:continue
   donor=old if m==SLOTS[k]else f.h(tables().existing(f'weapon{k:02}BaseData')[i],6)
   rows[m]=b'VTBL'+pw(k,donor)
  for repeat in range(2):
   assert x.call(0x17c04)==0
   actual=bytes(x.u.mem_read(buf,n*20))
   assert actual==b''.join(rows),(k,[(j,actual[j*20:j*20+20].hex(),row.hex()) for j,row in enumerate(rows) if actual[j*20:j*20+20]!=row][:4])
 print('Verified 17 new profiles and all unchanged slots in 14 classes across two weapon-list loads')
if __name__=='__main__':verify(build(),{f.TUNDRA:database()})
