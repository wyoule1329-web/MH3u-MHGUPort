import os
"""Run V2's quest_group and board handlers before and after the change.

Input: original V2 and RomFS ZIPs. No MHGU code or save is executed.
The game heap, resource API, installed-package checks and list insertion
are simulated. V2's registration, placement ordering and callback logic
are real ARM instructions from the mod, including the original V2 hooks.
"""
import sys, struct
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict
from runtime import asm
QID=11163
from unicorn import *
from unicorn.arm_const import *
P=struct.pack
def headers(path):
 out={}
 with ZipFile(path) as z:
  for k in z.namelist():
   if '/loc/quest/questData/questData_' in k and k.endswith('.ext'):
    b=z.read(k)
    q=int(k[-11:-4])
    assert struct.unpack_from('<I',b,12)[0]==q
    out[q]=b
 return out
stock=headers(os.environ.get('GIGGI_ROM','base/rom.zip'));project=headers(os.environ.get('GIGGI_V4','base/v4.zip'))|headers(os.environ.get('GIGGI_JHEN','base/Jhen-G4-v6-Update.zip'))
assert not stock.keys() & project.keys()
assert len(stock)==1849 and len(project)==283
project[11162]=Path("prior/romfs/nativeNX/loc/quest/questData/questData_0011162.ext").read_bytes()
assert QID not in stock and QID not in project
base=0x100000; main=0x600000; mem=0x400000; fr=mem+0x2000;sp=mem+0xe000
mgr=mem+0x31000;grp=mem+0x32000;boards=mem+0x33000
oldtab=mem+0x41000; newtab=mem+0x50000
def simulate(changed):
 ns=Path('Patch/exefs/subsdk1' if changed else 'prior/exefs/subsdk1').read_bytes()
 data={**stock,**project}
 for qid in ([QID] if changed else []): data[qid]=Path(f'Patch/romfs/nativeNX/loc/quest/questData/questData_{qid:07d}.ext').read_bytes()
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
 group=Path('quest_group.dat').read_bytes()
 rows=list(struct.iter_unpack('<IBBB',group[8:]))
 c.mem_write(oldtab,b''.join(P('<IIBBBx',0,*r) for r in rows))
 w(grp+0x64,len(rows));w(grp+0x6c,oldtab);w(fr+16,grp)
 call(0x138c)
 n=u(grp+0x64);tab=u(grp+0x6c)
 assert tab==newtab+8 and n==u(newtab+4)
 entries=[(q,g,f,t) for _,q,g,f,t in struct.iter_unpack('<IIBBBx',c.mem_read(tab,12*n))]
 assert len(entries)>1509 and sum(q==QID for q,_,_,_ in entries)==int(changed)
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
if __name__=='__main__':
 old,oldboard,oldcalls=simulate(False)
 new,newboard,newcalls=simulate(True)
 assert new==old+[(QID,0,0,1)]
 print('PASS all',len(old),'previous quest-group records preserve IDs, flags and save order. One append.')
 assert newboard.keys()==oldboard.keys()
 for star,ids in oldboard.items():
  expected=ids[:]
  if star==12:
   for q in (QID,):expected.insert(newboard[star].index(q),q)
  assert newboard[star]==expected,(star,ids,newboard[star])
 assert sum(ids.count(QID) for ids in newboard.values())==1
 assert [call for call in newcalls if call[1] not in (QID,)]==oldcalls
 inserted=[(q,st) for cursor,q,st in newcalls if q in (QID,)]
 assert inserted==[(QID,12)],inserted
 print('PASS original',sum(map(len,oldboard.values())),'simulated regular Hub entries keep their relative order over two passes.')
 print('PASS G2',len(oldboard[12]),'to',len(newboard[12]),'entries. One placement requested by the actual patched V2 board routine.')
 pos=newboard[12].index(QID)
 print('G2 order:',newboard[12][pos-1:pos+3])
