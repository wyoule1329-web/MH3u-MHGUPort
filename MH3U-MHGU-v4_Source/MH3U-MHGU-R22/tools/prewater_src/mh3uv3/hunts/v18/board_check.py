"""Additional board test. Requires the supplied base quest headers and group table."""
from patch18 import *
from collections import defaultdict
from unicorn import *
from unicorn.arm_const import *
import struct,sys
asm=encode
QID=11299
P=struct.pack
base=0x100000; main=0x600000; mem=0x400000; fr=mem+0x2000;sp=mem+0xe000
mgr=mem+0x31000;grp=mem+0x32000;boards=mem+0x33000
oldtab=mem+0x41000; newtab=mem+0x50000
def simulate(ns,data,group):
 c=Uc(UC_ARCH_ARM,UC_MODE_ARM);c.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A15)
 c.mem_map(base,0x300000);c.mem_map(mem,0x100000);c.mem_map(main,0x1900000)
 c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
 c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 def u(a):return int.from_bytes(c.mem_read(a,4),'little')
 def w(a,v):c.mem_write(a,P('<I',v))
 for j in range(3):
  off,va,size=struct.unpack_from('<3I',ns,16+j*16)
  c.mem_write(base+va,ns[off:off+size])
 # Model the loader's pointer fixups, using the module's dynamic table.
 dyn=base+12+u(base+16)
 tags=dict(struct.iter_unpack('<II',c.mem_read(dyn,88)))
 for a,kind in struct.iter_unpack('<II',c.mem_read(base+tags[17],tags[18])):
  assert kind==23
  w(base+a,base+u(base+a))
 w(base+0x1b1000,main);w(main+0x188ad90,mgr);w(mgr+0xb4,grp)
 w(main+0x188ae38,boards)
 # Simulate installed content, no-op log, Notes side effect, heap calls.
 for addr,ret in [(base+0xfa9c,1),(base+0xfed0,1),(base+0x101c0,1),(base+0xec2c,0),(base+0x150868,0),
                  (main+0x37a5ec,newtab),(main+0x37a654,0),(main+0x37a684,0),(main+0x37a628,0)]:
  c.mem_write(addr,asm(addr,f'movw r0,#{ret&65535}; movt r0,#{ret>>16}; bx lr'))
 def call(pc):
  c.reg_write(UC_ARM_REG_R0,fr);c.reg_write(UC_ARM_REG_SP,sp)
  try:c.emu_start(base+pc,base+pc+4,count=8000000)
  except UcError:
   print('failed in module at',hex(c.reg_read(UC_ARM_REG_PC)-base));raise
  assert c.reg_read(UC_ARM_REG_PC)==base+pc+4,hex(c.reg_read(UC_ARM_REG_PC)-base)
  assert c.reg_read(UC_ARM_REG_SP)==sp
  return c.reg_read(UC_ARM_REG_R0)
 rows=list(struct.iter_unpack('<IBBB',group[8:]))
 c.mem_write(oldtab,b''.join(P('<IIBBBx',0,*r) for r in rows))
 w(grp+0x64,len(rows));w(grp+0x6c,oldtab);w(fr+16,grp)
 call(0x138c)
 n=u(grp+0x64);tab=u(grp+0x6c)
 assert tab==newtab+8 and n==u(newtab+4)
 entries=[(q,g,f,t) for _,q,g,f,t in struct.iter_unpack('<IIBBBx',c.mem_read(tab,12*n))]
 assert len(entries)>1509 and sum(q==QID for q,_,_,_ in entries)==1
 # Set up enough of each loaded resource record for tour_board_c.
 rec={}
 for i,(q,h) in enumerate(data.items()):
  r=mem+0x61000+i*0x40;rec[q]=r
  c.mem_write(r,bytes(8)+h[12:12+40])
 w(boards+0x28,len(rec))
 calls=[]
 lists=defaultdict(list)
 def store(q,star):
  if q in lists[star]:return
  lists[star].append(q)
  if 0<=star<24:c.mem_write(boards+0x38+star*2,P('<H',len(lists[star])))
 def native(cpu,pc,size,unused):
  a,b,star,r=[cpu.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
  if pc==main+0x3ba50c:
   assert a==boards
   result=rec.get(b,0)
  elif pc==main+0x39b848:
   assert b==0
   result=a
  elif pc==main+0x3bb318:
   assert a==boards and rec[b]==r and u(r+8)==b and data[b][18]==star
   calls.append((current,b,star));store(b,star);result=0
  else:raise RuntimeError(hex(pc-main))
  cpu.reg_write(UC_ARM_REG_R0,result)
  cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 c.hook_add(UC_HOOK_CODE,native,begin=main+0x39b848,end=main+0x3bb318)
 passes=[]
 for run in range(2):
  lists.clear();calls.clear()
  c.mem_write(boards+0x38,bytes(48))
  for current,category,_,_ in entries:
   if not (10000<=current<20000 and current in rec and category!=127):continue
   star=data[current][18]
   c.mem_write(fr,P('<4I',boards,current,star,rec[current]))
   if call(0x13d4)==0:store(current,star)
  passes.append(({s:l[:] for s,l in lists.items()},calls[:]))
 assert passes[0]==passes[1]
 return entries,*passes[0]
def check(group,headers,old,new):
    assert digest(group)=='d7145de5cd1e20ab6f7021cf70bcb77c2f8f193ba321040fb4c72396709b7fbd'
    before=simulate(old,headers,group)
    after=simulate(new[NS],{**headers,QID:new[EXT]},group)
    assert before[0]==after[0] and before[1].keys()==after[1].keys()
    assert before[1][14].count(QID)==1 and after[1][13].count(QID)==1
    assert after[1][13][after[1][13].index(QID)-1]==11307
    for lists in [before[1],after[1]]:
        assert sum(lst.count(QID) for lst in lists.values())==1
    for star,x in before[1].items():
        y=after[1][star]
        assert [q for q in x if q!=QID]==[q for q in y if q!=QID]
        if star in (13,14): print('G'+str(star-10),len(x),'to',len(y))
    print('Board rebuilt twice per version.',len(after[0]),'group entries. White Squall appears once at G3 position',after[1][13].index(QID)+1)
def headers_from(folder):
    return {int(p.stem.split('_')[-1]):p.read_bytes() for p in folder.glob('questData_*.ext')}
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    base,mod,group,patch=map(Path,sys.argv[1:])
    headers={**headers_from(base),**headers_from(mod/ROOT/'loc/quest/questData')}
    with ZipFile(patch) as z:
        check(group.read_bytes(),headers,(mod/NS).read_bytes(),{k:z.read(k) for k in BEFORE})
