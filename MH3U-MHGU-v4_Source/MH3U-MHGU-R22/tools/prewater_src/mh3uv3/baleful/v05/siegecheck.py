"""Exercise the add-on in a synthetic ARM environment, with no game running."""
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
from runtime import *
def U(b):return struct.unpack_from('<I',b)[0]
base=0x100000;main=0x600000; mem=0x400000;fr=mem+0x2000;sp=mem+0x8000
def cpu(d):
 c=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 c.mem_map(base,0x300000);c.mem_map(mem,0x100000);c.mem_map(main,0x1900000)
 for i in range(3):
  off,va,sz=struct.unpack_from('<3I',d,16+i*16);seg=d[off:off+sz]
  assert sha256(seg).digest()==d[160+32*i:192+32*i]
  c.mem_write(base+va,seg)
 c.reg_write(UC_ARM_REG_SP,sp);c.reg_write(UC_ARM_REG_R0,fr)
 return c
def u(c,a):return U(c.mem_read(a,4))
def w(c,a,v):c.mem_write(a,struct.pack('<I',v))
def stop(c,entry,exits):
 seen=[]
 def watch(cpu,addr,sz,extra):
  if addr in exits:
   seen.append(addr);cpu.emu_stop()
 hook=c.hook_add(UC_HOOK_CODE,watch)
 c.emu_start(entry,0,count=60000)
 c.hook_del(hook)
 assert seen,hex(c.reg_read(UC_ARM_REG_PC))
 return seen[-1]
def extra(d):
 c=cpu(d)
 for r,val in [(UC_ARM_REG_R8,mem),(UC_ARM_REG_R5,232),(UC_ARM_REG_R4,fr+0x1000),(UC_ARM_REG_FP,fr+0x3000)]:c.reg_write(r,val)
 w(c,sp+16,0x1234)
 stop(c,base+0x15237c,[base+0x152380])
 assert c.reg_read(UC_ARM_REG_R0)==0x1234
 n=c.reg_read(UC_ARM_REG_R5)
 return [(u(c,mem+j*4),c.mem_read(fr+4096+j,1)[0],c.mem_read(fr+0x3000-0x4f8+j,1)[0]) for j in range(232,n)]
QID=11162
d=Path('Patch/exefs/subsdk1').read_bytes()
def init(ns):
    c=cpu(ns)
    c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    w(c,base+0x1bd454,base+0x1b1000)
    w(c,base+0x1b1000,main)
    w(c,main+0x188ad90,mem+0xa000)
    w(c,main+0x188ae38,mem+0xb000)
    c.mem_write(base+0xec2c,asm(0,'bx lr'))
    return c
def quest(c,q,posted=0):
    w(c,mem+0xa000+0xe0,q)
    w(c,mem+0xb000+0xd68,posted)
def call(c,addr,ret=mem+0x4500,r1=0,r0=fr,until=None):
    c.reg_write(UC_ARM_REG_R0,r0)
    c.reg_write(UC_ARM_REG_R1,r1)
    c.reg_write(UC_ARM_REG_LR,ret)
    stop(c,base+addr,[ret if until is None else base+until])
    assert c.reg_read(UC_ARM_REG_SP)==sp
    return c.reg_read(UC_ARM_REG_R0)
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
