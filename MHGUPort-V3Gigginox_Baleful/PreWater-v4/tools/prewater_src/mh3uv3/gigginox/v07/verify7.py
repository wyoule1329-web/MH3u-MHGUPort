"""Re-open the final archive. Check the texture bytes and run the mod's parts
callback in an isolated ARM CPU with simulated quest and monster structures."""
from restore7 import *
from review import getmm
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM
from unicorn.arm_const import *
import struct
def masks_in_module(binary):
 root=0x100000;main=0x600000;ram=0x400000
 stack=ram+0x8000;actor=ram+0x12000;record=ram+0x24000
 c=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 for base,size in [(root,0x300000),(ram,0x100000),(main,0x1900000)]:c.mem_map(base,size)
 def word(a,v):c.mem_write(a,pack('<I',v))
 def value(a):return up('<I',c.mem_read(a,4))[0]
 for i in range(3):
  a,ofs,sz=up('<3I',binary,16+i*16);data=binary[a:a+sz]
  assert hashlib.sha256(data).digest()==binary[160+i*32:192+i*32]
  c.mem_write(root+ofs,data)
 c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 word(root+0x1bd454,root+0x1b1000);word(root+0x1b1000,main)
 word(main+0x188ad90,ram+0xa000);word(main+0x188ae38,ram+0xb000)
 word(record+0x370,5000)
 def frame(qid,posted,actor_id,anger,start,valid=True):
  word(ram+0xa000+0xe0,qid);word(ram+0xb000+0xd68,posted)
  word(actor+0xb5f0,actor_id);word(actor+0x1428,record if valid else 0)
  word(record+0x518,anger)
  for i in range(16):word(actor+0x110+i*4,start if not i else 0x26702b30+i)
  before=bytes(c.mem_read(actor,0xb600))
  regs=[UC_ARM_REG_R0+i for i in range(13)]+[UC_ARM_REG_SP,UC_ARM_REG_LR]
  for j,reg in enumerate(regs):c.reg_write(reg,j+27)
  c.reg_write(UC_ARM_REG_R4,actor);c.reg_write(UC_ARM_REG_SP,stack);c.reg_write(UC_ARM_REG_LR,ram+0x5060)
  saved=[c.reg_read(reg)for reg in regs]
  # Use the PreWater IPS landing stub. Stop at the host's continuation.
  c.emu_start(root+0x119424,root+0x82f0,count=15000)
  assert c.reg_read(UC_ARM_REG_PC)==root+0x82f0
  assert [c.reg_read(reg)for reg in regs]==saved
  after=bytes(c.mem_read(actor,0xb600))
  assert before[:0x110]==after[:0x110] and before[0x114:]==after[0x114:]
  return value(actor+0x110)
 return frame
def verify_code(v6,final):
 assert len(v6)==len(final)
 diff=[i for i,(a,b)in enumerate(zip(v6,final))if a!=b]
 assert all(160<=x<192 or 0x178c34<=x-256<0x178c38 or 0x178ee0<=x-256<0x178f34 for x in diff)
 old=masks_in_module(v6);patched=masks_in_module(final)
 mask=0x10001;count=0
 for actor in (3,0xc03,0x103,44,0x102c,0):
  for qid,posted in [(11162,0),(0,11162),(11159,0),(11208,0),(11162,11208),(11162,11162),(0,0)]:
   for initial in (0,1,0x10000,0x10001,0x4062,0xfffcfffe,0xffffffff):
    for mode in (0,1,2,1,0):
     value=patched(qid,posted,actor,mode,initial)
     targeted=(posted or qid)==11162 and actor in (3,0xc03)
     expected=(initial&~mask)|(0x10000 if mode==1 else 1) if targeted else initial
     assert value==expected
     count+=1
 assert patched(11162,0,3,1,0x4001,False)==0x4001
 print('PASS',count,'late parts updates in the ARM simulation plus an absent actor record. Solo and posted Gigginox, Khezu, Red Khezu, Giggi and other controls.')
 # Simulate the same host-side reset on each frame, even while already angry.
 trace=[];prior=[]
 for mode in (0,1,1,0,1,2,0):
  for frame,seq in [(old,prior),(patched,trace)]:
   seq.append(frame(11162,0,3,mode,0x0843)&mask)
 assert prior==[1]*7 and trace==[1,65536,65536,1,65536,1,1]
 print('PASS Forced normal-skin reset before the late callback. v6 remained normal in this simulation. v7 restored the dark group on every rage frame and the normal group after rage.')
 return trace
def verify_maps(before,after,inputs):
 assert len(before)==len(after)==671
 assert [x[:2]for x in before]==[x[:2]for x in after]
 assert [i for i in range(671)if before[i]!=after[i]]==[0,3]
 m,im,mats=getmm(after)
 assert mats[1][0]==4 and mats[0][0]==1
 assert all((a['group'],a['material'])==(0,1) for a in m['mesh_list']if a['group']==0)
 assert sum(x['group']==16 and x['visible']and x['material']==0 for x in m['mesh_list'])==7
 assert sum(x['group']==0 and x['visible']and x['material']==1 for x in m['mesh_list'])==7
 skin=coverage(m,(5,6,14,15,22,23,28))
 skin[816:1008,640:832]=False
 glands=coverage(m,(3,12,20))
 keep=list(keep_masks(m))
 for i in (3,0):
  a=before[i][2];b=after[i][2]
  assert tex.reencode_gu_container(b)==b
  total=0
  for level,(mask,(prev,_),(cur,_),raw) in enumerate(zip(keep,target_blocks(a),target_blocks(b),cafe_mips(inputs[i]),strict=True)):
   assert np.array_equal(cur[:,:,:8],prev[:,:,:8])
   assert np.array_equal(cur[mask],prev[mask])
   assert np.array_equal(cur[~mask,8:],raw[~mask])
   if level<3:
    k=level+2
    assert np.array_equal(cur[816>>k:1008>>k,640>>k:832>>k],prev[816>>k:1008>>k,640>>k:832>>k])
   total+=int((~mask).sum())
  actual=tex.decode(b)
  rgb=tex.decode(gx.gu(inputs[i],'bc1'))
  assert np.array_equal(actual[skin,:3],rgb[skin,:3])
  assert np.array_equal(actual[glands],tex.decode(a)[glands])
  print('PASS',SOURCES[i][0].split('\\')[-1],'-',total,'original color blocks across all 11 levels.',int(skin.sum()),'mapped full-size body pixels match MH3U exactly.')
 print('PASS Both sac texture tiles, purple glands and gloss retained. All 669 remaining resources including the model, motions, broken-part maps and attack data are byte-identical to v6.')
