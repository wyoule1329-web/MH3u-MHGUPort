from plugin import *
import sim as s
from unicorn.arm_const import *
def equipped(b):
 x=s.Sim(b)
 x.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
 x.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 return x
def attacks_test(b):
 x=equipped(b);o=s.ACT;r=s.R;c=s.M+CTX
 x.put(s.REC+0x370,2000)
 x.put(s.MGR+0xe0,Q)
 x.put(r,o);x.put(r+16,o)
 # Install the build's real IPS redirect. Stub only the GU function body
 # after the original entry prologue, beyond the mod's hook and trampoline.
 ip=get('exefs/FB08F1D20FD1204FE7070672777F869B.ips')
 item=struct.pack('>IH',0x100+0x7dc2c,4)
 assert ip.count(item)==1
 pos=ip.index(item)+len(item)
 redirect=ip[pos:pos+4]
 assert redirect==asm(s.G+0x7dc2c,'add pc,pc,#0x27c0000')
 x.u.mem_write(s.G+0x7dc2c,redirect)
 x.stub(s.G+0x7dc34,'''str r1,[r0,#0x900]
 str r2,[r0,#0x904]
 ldr ip,[r0,#0x908]
 add ip,ip,#1
 str ip,[r0,#0x908]
 add sp,sp,#4
 pop {r4-r11,pc}''')
 def action(cat,act,serial):
  x.put(o+0x73e0,cat+(act<<8))
  x.put(o+0x73e8,serial)
 def step(frame):
  x.put(o+0x500,struct.unpack('<I',struct.pack('<f',frame))[0])
  x.call(0x178a00)
  x.call(0x178c00)
  return x.get(c+8)
 def attack(idx,slot=0):
  x.put(r+4,slot);x.put(r+8,idx);x.put(r+12,92)
  assert x.call(0x178a40)==0
  assert (x.get(r),x.get(r+4),x.get(r+12))==(o,slot,92)
  return x.get(r+8)
 action(7,109,1)
 assert attack(17)==17
 step(88);assert x.get(o+0x908)==0
 action(7,110,2)
 for f in [1,73,87.95]:step(f)
 assert x.get(o+0x908)==0
 for f in [88.05,89,90,121,122,170]:step(f)
 assert (x.get(o+0x900),x.get(o+0x904),x.get(o+0x908))==(0,84,1)
 action(1,35,3)
 assert step(147.9)==0
 assert attack(17)==17
 assert step(148)==2700
 assert step(149)==2699
 assert step(187)==2698
 action(7,110,4)
 assert step(90)==2697
 assert x.get(o+0x904)==85 and x.get(o+0x908)==2
 step(92);assert x.get(o+0x908)==2
 action(7,109,5)
 assert attack(17)==59
 step(89);assert x.get(o+0x908)==2
 action(7,2,6)
 for j in range(86):
  tail=j in TAIL or (32<=j<42 and ADDED[j-32]in TAIL)
  assert attack(j,j%2)==j+42*tail,j
 for q in [11294,11216,0,11368]:
  x.put(s.MGR+0xe0,q)
  assert attack(17)==17
 x.put(s.MGR+0xe0,Q)
 ticks=x.get(c+8)
 for j in range(ticks-1):x.call(0x178a00)
 assert x.get(c+8)==1 and attack(17)==59
 assert step(31)==0 and attack(17)==17
 action(1,35,7);assert step(150)==2700
 x.put(s.REC+0x370,0)
 assert step(155)==0 and not x.get(c)
 x.put(s.REC+0x370,20)
 action(1,35,8);assert step(155)==2700
 x.put(s.MGR+0xe0,11294)
 assert step(156)==0 and not x.get(c)
 action(1,35,9)
 x.put(s.MGR+0xe0,Q)
 assert step(150)==2700
 action(7,109,10)
 x.u.reg_write(UC_ARM_REG_R1,0)
 x.u.reg_write(UC_ARM_REG_R2,17)
 x.u.reg_write(UC_ARM_REG_R3,0)
 x.call(s.G-s.M+0x7dc2c,o)
 assert x.get(o+0x904)==59 and x.get(o+0x908)==3
 step(91);assert x.get(o+0x908)==3
 print('ARM simulation passed for native and missing spin events, 86 attack slots, 148-frame threshold, 2700 ticks, death and quest change.')
def drops_test(b):
 x=equipped(b)
 x.put(s.MGR+0xe0,Q);x.put(s.R,s.ACT);x.put(s.R+4,37)
 x.put(s.ACT+164,s.REC);x.put(s.REC+44,4)
 assert x.call(0x179a00)==1
 assert x.u.mem_read(x.get(s.R),468)==core[0x179d00:0x179d00+468]
 print('Live G-rank capture and break lookup in module simulation passed.')
if __name__=='__main__':
 b=plugin()
 attacks_test(b);drops_test(b)
