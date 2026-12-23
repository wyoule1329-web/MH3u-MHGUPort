import sys
sys.path.insert(0,'Lucent-v2/src')
from test_runtime import *
from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
s=Sim(zipfile.ZipFile('Lucent-v2/build/Lucent-overlay.zip').read(ROOT+'exefs/subsdk1'))
s.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
s.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
for qid in (Q,11153,11216):
 for area in (0,1):
  s.put(MGR+0xe0,qid)
  s.put(R,TABLE)
  s.put(R+16,ACT)
  s.put(ACT+0x94,18)
  s.put(ACT+0x98,area)
  s.call(0x179800)
  print(qid,area,hex(s.get(R)),struct.unpack('<fhh',s.u.mem_read(s.get(R)+44,8)))
