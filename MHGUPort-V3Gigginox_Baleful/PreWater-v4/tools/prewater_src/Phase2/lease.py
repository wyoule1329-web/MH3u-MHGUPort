from base import *
from sim import Sim,M,G,A,R,TABLE,MGR
from unicorn.arm_const import *
def engine(b=core):
 x=Sim(b)
 x.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
 x.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 return x
def issue(x,i,q):
 x.put(MGR+0xe0,q)
 x.u.reg_write(UC_ARM_REG_R1,TABLE)
 return x.call(0x1d11c,i)
