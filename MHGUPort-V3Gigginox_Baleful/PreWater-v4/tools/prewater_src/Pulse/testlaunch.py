from volley import *
from fight import equipped,s,attacks_test,drops_test
from quills import quills
from unicorn.arm_const import *
def release(b,abi):
 x=equipped(b);o=s.ACT;r=s.R;g=s.G;m=s.M;a=s.A;rec=s.REC
 x.put(s.MGR+0xe0,Q);x.put(rec+0x370,4000)
 x.put(r,o);x.put(r+16,o)
 mgr=a+0x50000;row=173
 x.put(g+0x1892550,mgr)
 x.put(m+RAM+12,row+1)
 x.put(g+FAMILY+row*12+4,abi)
 for kind,vt in ((48,V00),(64,V01)):
  ptr=a+0x60000+kind*16
  x.put(g+vt+20,ptr)
  x.stub(ptr,f'mov r0,#{kind}')
 x.stub(g+0xc1708,'''str r1,[r2]
 mov r1,#10
 str r1,[r2,#4]
 str r1,[r2,#8]''')
 x.stub(g+0x7dc2c,'nop')
 for typ,addr in [(48,0x3f94a8),(64,0x3faf28)]:
  x.stub(g+addr,f'''cmp r0,#{typ}
  movne r0,#0
  bxne lr
  movw r0,#0
  movt r0,#0x808
  ldr r1,[r0]
  add r0,r0,r1,lsl #7
  add r0,r0,#64''')
 x.stub(g+0x48c4f0,'''movw r2,#0
 movt r2,#0x808
 ldr r3,[r2]
 add r3,r3,#1
 str r3,[r2]
 str r0,[r1,#68]
 mov r0,r1''')
 count=lambda:x.get(a+0x80000)
 def step(cat,act,serial,frame):
  x.put(o+0x73e0,cat+256*act);x.put(o+0x73e8,serial)
  x.put(o+0x500,struct.unpack('<I',struct.pack('<f',frame))[0])
  x.call(0x178a00);x.call(0x178c00)
 def check(i,j):
  p=a+0x80000+128*i+64
  assert [x.get(p+off)for off in [0,4,8,12,68]]==[g+(V00 if abi==48 else V01),row,j,o,mgr]
  if abi==64:assert x.get(p+16)==143
 assert count()==0
 step(7,1,3,68);step(7,1,3,72.9);assert count()==0
 step(7,1,3,73.1);step(7,1,3,77);step(7,1,3,86)
 if abi not in (48,64):
  assert count()==0;return
 assert count()==5,count()
 for i in range(5):check(i,i+3)
 step(7,109,4,96);assert count()==5
 step(1,35,5,150);step(7,110,6,93.9);assert count()==5
 step(7,110,6,94.5);step(7,110,6,109);assert count()==8
 for i in range(3):check(5+i,i)
 # Observe a native provider requesting and successfully spawning family 00.
 for serial,returned,expected in [(7,s.TABLE,8),(8,0,13)]:
  step(7,1,serial,68)
  x.u.reg_write(UC_ARM_REG_R4,o)
  x.call(0x179130)
  assert x.get(m+CTX+28)==serial+1
  x.u.reg_write(UC_ARM_REG_R7,returned)
  x.put(r+16,mgr)
  x.call(0x179170)
  x.put(r+16,o)
  step(7,1,serial,74)
  assert count()==expected
 for i,q in enumerate([11294,11216,0]):
  x.put(s.MGR+0xe0,q);step(7,1,12+i,75)
 x.put(s.MGR+0xe0,Q)
 x.put(g+0x1892550,0);step(7,1,20,75)
 x.put(g+0x1892550,mgr)
 x.put(m+RAM+12,0);step(7,1,21,75)
 x.put(m+RAM+12,row+1);step(7,1,22,93)
 assert count()==13
 print(abi,'byte shell calls passed for missing, successful and failed native requests, timing, charge, guards and duplicate suppression.')
def test(b):
 for abi in (48,64,0,37):release(b,abi)
 attacks_test(b);drops_test(b);quills(b)
if __name__=='__main__':test(volley())
