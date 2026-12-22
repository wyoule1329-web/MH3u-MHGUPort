from swim import *
from tests import work,passboard
from unicorn.arm_const import UC_ARM_REG_R1
def swimtest(b):
 x=test7.equipped(b);orig=test7.equipped(v9)
 for slot in range(7):
  for kind,group,area,stage in [(3,7,7,0),(4,1,1,6),(3,255,7,0),(3,7,1,6),(4,7,7,0),(3,1,7,0)]:
   for v in (x,orig):
    v.put(s.R,kind+256*group);v.put(s.R+0x17,stage+256*area)
    v.u.reg_write(UC_ARM_REG_R1,slot);v.call(0xf15e8)
   if (kind,group,area)==(3,7,7):
    k=slot%6
    data=struct.unpack('<5f',x.u.mem_read(s.R+0x30,20))
    assert list(data)==[*nodes[k][:3],0.,410.] and (x.get(s.R+0x48)&255)==k,(slot,data)
   else:assert x.u.mem_read(s.R,80)==orig.u.mem_read(s.R,80)
 print('6 patrol zones and rollover OK. Ship pack and other groups byte-identical')
 # Run live callback through its pack and effect call sites. Provide game-side stubs.
 a=s.ACT;rec=s.REC;vt=s.A+0x50000
 x.put(a,vt);x.put(vt+1000,s.A+0x60000)
 x.put(a+0x1428,rec);x.put(a+0x1054,7);x.put(a+0x7420,1)
 x.put(a+0x73e0,0x0303);x.put(rec+0x5ce4,7);x.put(rec+0x1a1,2)
 x.put(rec+0x50,8192)
 x.stub(s.M+0xf2e58,'mov r0,#0')
 x.stub(s.M+0xed3e4,'mov r0,#0')
 x.u.mem_write(s.M+0xf6684,asm(s.M+0xf6684,'sub sp,fp,#0x1c\npop {r4-r11,pc}'))
 x.stub(s.G+0xbf6e8,'movw r2,#0\nmovt r2,#0xc396\nvmov s0,r2')
 x.stub(s.G+0xbf7bc,'ldr r2,[r0,#0x10]\nvstr s0,[r2,#0x5c]')
 x.put(a+16,rec)
 x.stub(s.A+0x60000,'ldr r2,[r0,#32]\nadd r2,r2,#1\nstr r2,[r0,#32]')
 def run(n):
  for _ in range(n):x.call(0xf664c,a)
 for o,other in [(a+0x1054,1),(a+0x7420,0),(rec+0x5ce4,255),(rec+0x5cb6,1),(a+0x73e0,11),(a+0x73e0,7)]:
  old=x.get(o);x.put(o,other);run(165);x.put(o,old)
 assert x.get(a+32)==0
 for i in range(301):
  x.u.mem_write(rec+64,struct.pack('<3f',float(i)*.4,0.,-310.))
  run(1)
 assert x.get(a+32)==0
 x.put(rec+0x1a1,3);run(150)
 assert x.get(a+32)==0
 run(1)
 assert (x.get(a+32),x.get(rec+0x50),x.get(rec+0x5c))==(1,0,0xc3960000)
 x.put(a+0x73e0,0x0906);run(151)
 assert x.get(a+32)==2
 print('Motion and action changes reset the Delex timer. Simulated stationary dive and swim each recovered once.')
 for a,b in zip(route,route[1:]+[route[0]]):
  for x,z in np.linspace(a,b,100):
   assert abs(hr.floor(7,(x,0,z))+3)<.05,(x,z)
 print('600 floor samples along loop OK')
if __name__=='__main__':
 b=build(water);swimtest(b);work(b);passboard(b)
