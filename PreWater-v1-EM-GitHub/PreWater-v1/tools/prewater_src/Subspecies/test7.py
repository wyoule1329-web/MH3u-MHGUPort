from fix7 import *
from find import msg
import assets6
def equipped(b):
 x=s.Sim(b)
 x.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
 x.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 return x
def gate(b):
 x=equipped(b)
 x.stub(s.G+0x3b2174,'''movw r3,#0
 movt r3,#0x0802
 ldr r0,[r3]
 cmp r1,r0
 moveq r0,#1
 movne r0,#0
 ldr r2,[r3,#4]
 add r2,r2,#1
 str r2,[r3,#4]
 str r1,[r3,#8]''')
 x.put(s.R+4,s.TABLE)
 def trial(q,op):
  x.put(s.TABLE,0xef345678)
  x.put(s.R+8,q);x.put(s.REC,op);x.put(s.REC+4,0)
  assert x.call(0x17a100)==1 and x.get(s.TABLE)>>8==0xef3456
  return x.get(s.TABLE)&255,x.get(s.REC+4),x.get(s.REC+8)
 if b==raw:
  assert trial(STEEL,11303)==(0,1,11301)
  print('V1 missing Steel reproduced when regular Uragaan is unlocked but Lavasioth is locked')
  return
 for i,op in enumerate(regular()):
  assert trial(STEEL,op)==(1,i+1,op)
 for op in [0,11102,11201,11293,11294,11315,11341,11342,11405]:
  assert trial(STEEL,op)==(0,64,11367)
 assert trial(GREEN,11201)==(1,1,11201)
 assert trial(11268,11303)==(0,1,11301)
 print('All 64 G3 gating cases and 9 negative tests passed. G2 and existing Coastal Volcano gate preserved.')
def board(b):
 x=equipped(b)
 x.stub(s.G+0x3ba50c,'''movw r2,#11293
 cmp r1,r2
 mov r0,#0
 movteq r0,#0x801''')
 x.stub(s.G+0x39b848,'nop')
 x.stub(s.G+0x3bb318,'''mov ip,#0
 movt ip,#0x0806
 stmia ip,{r0-r3}
 ldr r1,[ip,#16]
 add r1,r1,#1
 str r1,[ip,#16]''')
 rec=v6(NX+'loc/quest/questData/questData_0011293.ext')[4:]
 anchor=quest(11303)[-1][2][4:]
 x.u.mem_write(s.REC,anchor)
 log=s.A+0x60000
 for q,star,mode in [(11303,13,'ok'),(11303,12,'ok'),(11293,13,'ok'),(11304,13,'ok'),(11303,13,'id'),(11303,13,'star'),(11303,13,'tour'),(11303,13,'ok')]:
  x.u.mem_write(s.ACT,rec)
  if mode=='id':x.put(s.ACT+8,11294)
  if mode=='star':x.put(s.ACT+12,12<<16)
  if mode=='tour':x.put(s.ACT+12,(13<<16)+3)
  x.put(s.R,s.TABLE);x.put(s.R+4,q);x.put(s.R+8,star);x.put(s.R+12,s.REC)
  x.put(log+16,0)
  before=x.u.mem_read(s.R,16)
  assert x.call(0x126b0)==0
  assert before==x.u.mem_read(s.R,16)
  should=q==11303 and star==13 and mode=='ok' and b!=raw
  assert x.get(log+16)==int(should),(q,star,mode,x.get(log+16))
  if should:assert [x.get(log+j*4)for j in range(4)]==[s.TABLE,11293,13,s.ACT]
 print('G3 early board insertion, incorrect records, unrelated quests and recursion guards passed' if b!=raw else 'V1 had no early placement')
def verify(b):
 names=msg(next(d for n,t,d in arc((gu/'eng/arc/resident_eng.arc').read_bytes())if n=='eng/GUI/06_msg/monsterName_eng'))
 x=equipped(b)
 for h,base,ref in [('Nargacuga',31,11216),('Uragaan',36,11303)]:
  assert names[base]==h and x.get(s.M+0x1bce9c+4*base)==base and quest(ref)[-1][2][214]==base+1
 gate(raw);board(raw)
 gate(b);board(b)
 files=unpack();files[f.SUB]=b
 mod=inspect.getsource(arm)
 for a,c in [('ldr r0,[r4,#8]','mov r0,#1'),('0,32,37,39,40','0,31,32,36,37,39,40'),('(11293,37):238,(11294,32):239\')','(11293,36):238,(11294,31):239\'),(\'(PEAK,39,235)]\',\'(PEAK,39,235),(11293,36,238),(11294,31,239)]\')')]:
  assert a in mod
  mod=mod.replace(a,c)
 mod=mod.replace("rerun(fieldcheck.lookup,[","rerun(fieldcheck.lookup,[('==ANCHOR[H[m][-1]]','==(11301 if v else 11367)'),")
 ns=dict(arm.__globals__);exec(mod,ns);ns['arm'](files)
 paths(files)
 assets6.verify(files)
if __name__=='__main__':verify(module7())
