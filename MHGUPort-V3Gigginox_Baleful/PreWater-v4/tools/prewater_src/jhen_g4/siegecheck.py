exec(open('armcheck.py').read().split('old=extra')[0])
s=open('armcheck.py').read()
exec(s[s.index('def init('):s.index('from mod import gs,vs')])
def machine(ns=d):
 c=init(ns)
 dyn=base+12+u(c,base+16)
 tags=dict(struct.iter_unpack('<II',c.mem_read(dyn,88)))
 for p,k in struct.iter_unpack('<II',c.mem_read(base+tags[17],tags[18])):
  assert k==23
  w(c,base+p,base+u(c,base+p))
 for p in (0xfa9c,0xfed0,0x101c0):c.mem_write(base+p,asm(0,'mov r0,#1;bx lr'))
 w(c,base+0x1b1000,main)
 w(c,base+0x1bd454,base+0x1b1000)
 return c
if __name__=='__main__':
 c=machine()
 for q in (11150,11151,11161,11160):
  quest(c,q)
  print('owner',q,call(c,0x10908,r1=mem,r0=q),u(c,mem))
  print('stage',q,hex(call(c,0x10b18,r0=q)))
  w(c,fr+4,92);call(c,0x28c,until=0x290) if q in (11160,11161) else call(c,0x28c,until=0xe0d8)
  print(hex(u(c,fr+4)))
  if q in (11160,11161):
   assert u(c,fr+4)==0xc5c+(q-11160)*256
   assert call(c,0x17fcac,ret=main+0x657044,r1=92)==(245 if q==11161 else 216)
   w(c,fr+4,92);assert call(c,0x17fc00)==1 and u(c,fr)==298+q-11160
 exec(s[s.index('def bind_test'):])
 for q in (648,649,1072,10345,10676,10677,11150,11151,11161,11160,11103):
  c=machine();quest(c,q)
  assert call(c,0xdd18,r0=12)==(12 if q==11103 else 92)
  w(c,fr+4,12);c.reg_write(UC_ARM_REG_R0,fr)
  pc=stop(c,base+0x28c,[main+0x15334c,base+0x290])
  if q==11103:
   assert pc==base+0x290
   continue
  assert pc==main+0x15334c and c.reg_read(UC_ARM_REG_R1)==92
  c=machine();quest(c,q)
  w(c,fr+4,92)
  call(c,0x28c,until=0x290 if q in (11160,11161) else 0xe0d8)
  assert u(c,fr+4)==(0xc5c+(q-11160)*256 if q in (11160,11161) else 92)
  assert call(c,0x10b18,r0=q)==base+0x1b92f0
 print('PASS host actor, stage, stand-in and nested archive selection. All eight Dah’ren quests still request the original archive. Normal Lao control passed.')
