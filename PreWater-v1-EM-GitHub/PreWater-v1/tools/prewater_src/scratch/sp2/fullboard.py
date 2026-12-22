from sim import *
s=Sim(zipfile.ZipFile('Sandy-Plains-v2/build/Sandy-Plains-G1-v2-update.zip').read(ROOT+'exefs/subsdk1'))
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
s.put(R,TABLE);s.put(R+4,11103);s.put(R+8,11);s.put(R+12,REC);s.put(REC+12,11<<16|1)
s.stub(G+0x3ba50c,'mov r0,r1')
s.stub(G+0x39b848,'''mov r2,#0
movt r2,#0x0801
str r0,[r2,#8]
mov r0,r2''')
s.put(ACT+12,11<<16|3)
s.stub(G+0x3bb318,'ldr ip,[r0]\nadd ip,ip,#1\nstr ip,[r0]\nstr r1,[r0,ip,lsl #2]')
s.call(0x126b0)
print(s.get(TABLE),[s.get(TABLE+4*i+4) for i in range(min(35,s.get(TABLE)))])
