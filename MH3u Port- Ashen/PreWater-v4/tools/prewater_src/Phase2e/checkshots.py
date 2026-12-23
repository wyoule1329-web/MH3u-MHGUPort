from green2e import *
from lease import engine as equipped
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import *
import sim as s
def release(b,abi,green):
 x=equipped(b);o=s.ACT;r=s.R;g=s.G;m=s.M;a=s.A;rec=s.REC
 x.put(s.MGR+0xe0,11294 if green else Q);x.put(rec+0x370,4000)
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
 movw r0,#0
 movt r0,#0x809
 sub r3,r3,#1
 add r0,r0,r3,lsl #13
 movw r2,#0x136c
 str r1,[r0,r2]
 mov r2,#1
 str r2,[r0,#12]''')
 def asfloat(v):return struct.unpack('<f',struct.pack('<I',v))[0]
 def invoke(uc,addr,sz,arg):
  dx,dz=(asfloat(uc.reg_read(n))for n in [UC_ARM_REG_S0,UC_ARM_REG_S1])
  uc.reg_write(UC_ARM_REG_S0,f32(math.atan2(dx,dz)))
 x.stub(g+0x13efd70,'nop')
 x.u.hook_add(UC_HOOK_CODE,invoke,begin=g+0x13efd70,end=g+0x13efd70)
 count=lambda:x.get(a+0x80000)
 def step(cat,act,serial,frame):
  x.put(o+0x73e0,cat+256*act);x.put(o+0x73e8,serial)
  x.put(o+0x500,struct.unpack('<I',struct.pack('<f',frame))[0])
  x.call(0x178a00);x.call(0x178c00)
 def check(i,j):
  p=a+0x80000+128*i+64
  assert [x.get(p+off)for off in [0,4,8,12,68]]==[g+(V00 if abi==48 else V01),row,[13,8,14,12,13,8,14,15][j],o,mgr]
  if abi==64:assert x.get(p+16)==143
 assert count()==0
 if green:x.put(rec+0x518,1)
 step(7,1,3,68);step(7,1,3,72.9);assert count()==0
 step(7,1,3,73.1);step(7,1,3,77);step(7,1,3,86)
 if abi not in (48,64):
  assert count()==0;return
 assert count()==5,count()
 for i in range(5):check(i,i+3)
 step(7,109,4,96);assert count()==5
 if not green:step(1,35,5,150);step(7,110,6,93.9);assert count()==5
 if not green:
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
 else:
  for serial,returned,expected in [(7,s.TABLE,5),(8,0,10)]:
   step(7,1,serial,68)
   x.u.reg_write(UC_ARM_REG_R4,o)
   x.u.reg_write(UC_ARM_REG_R5,37)
   x.u.reg_write(UC_ARM_REG_R3,m+0x181d80+3*16)
   x.call(0x181c20)
   assert x.get(m+GSTATE+16)==serial+1
   x.u.reg_write(UC_ARM_REG_R7,returned)
   x.put(r+16,mgr)
   x.call(0x177020)
   x.put(r+16,o)
   step(7,1,serial,74)
   assert count()==expected,(serial,count(),expected)
  for addr,bad,ok in [(rec+0x370,0,4000),(o+0xb5f0,45,37),(rec+0x2c0,3,2)]:
   x.put(addr,bad);step(7,1,11,74);x.put(addr,ok)
 for i,q in enumerate([11216,11217,0]):
  x.put(s.MGR+0xe0,q);step(7,1,12+i,75)
 x.put(s.MGR+0xe0,11294 if green else Q)
 x.put(g+0x1892550,0);step(7,1,20,75)
 x.put(g+0x1892550,mgr)
 x.put(m+RAM+12,0);step(7,1,21,75)
 x.put(m+RAM+12,row+1);step(7,1,22,93)
 assert count()==(10 if green else 13)
 x.put(m+RAM+12,row+1)
 def action(act,serial,phase,frame,expected):
  x.u.mem_write(rec+0x1a1,bytes([phase]))
  start=count()
  for f in [frame,frame+.25,frame+1]:step(7,act,serial,f)
  assert count()==start+expected,(act,serial,phase,frame,count(),start)
 if not green:step(1,35,22,150)
 action(111,23,1,9,0)
 if not green:
  for i,act in enumerate([108,111,112]):action(act,24+i,2,10,5)
  action(112,26,3,96,3)
  action(113,27,1,96,3)
  action(113,27,2,96,3)
 for i,act in enumerate([8,9,115,116,*range(119,127)]):
  action(act,30+i,1,55,0)
  action(act,30+i,2,55,0 if green else 5)
 if green:
  for j,(rage,num) in enumerate([(0,3),(1,5),(2,3),(0,3),(1,5)]):
   x.put(rec+0x518,rage)
   start=count()
   action(1,50+j,0,74,num)
   for i in range(num):check(start+i,i+(3 if num==5 else 0))
   assert x.get(m+GSTATE+24)==0
  print('Green',abi,'byte format. Normal and tired three shots, enraged five. Native success, failure, release windows and duplicate suppression passed.')
  x.put(rec+0x518,1)
 for i,(dx,dy,dz) in enumerate([(0,550,-550),(540,330,0),(-540,190,0),(220,100,270),(-400,42,-210),(0,300,0)]):
  xyz=(128,42,-300)
  for j,k in enumerate(xyz):x.put(rec+64+4*j,f32(k))
  x.put(rec+84,4096)
  pos=[x+y for x,y in zip(xyz,(dx,dy,dz))]
  code=''
  for j,k in enumerate(pos):
   code+=imm('r0',f32(k))+f'str r0,[r2,#{4*j}]\n'
  x.stub(g+0xc1708,code)
  x.u.ctl_remove_cache(g+0xc1708,g+0xc1740)
  ix=count()
  action(1,80+i,0,74,5)
  center=math.atan2(dx,dz)*65536/(math.pi*2) if dx or dz else 4096+32768
  for j in range(5):
   sh=a+0x90000+8192*(ix+j)
   assert x.get(sh+0xfec)==(int(center)+(j-2)*3641)&65535,(i,j,x.get(sh+0xfec),center)
   assert x.get(sh+0xfe8)in range(315,991)
   y=asfloat(x.get(sh+68))
   assert y==42+max(90,min(165,dy)),y
  assert x.get(rec+84)==4096
 if green:
  # All 255 other action numbers, including the former slam window.
  start=count()
  for act in range(256):
   if act==1:continue
   for frame in (55,74):
    step(7,act,300+act,frame)
  for cat in range(256):
   if cat!=7:step(cat,1,600+cat,74)
  assert count()==start
  print('Green negative controls. No added fan on 255 other actions or 255 other categories.')
  pl=a+0x48000
  source=pos # last joint is directly over the body, facing cannot supply test yaw
  x.stub(g+0xc2eb4,'nop')
  looked=[]
  def select(uc,addr,sz,arg):
   assert [uc.reg_read(n)for n in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]==[o,3,5]
   looked.append(addr)
   uc.reg_write(UC_ARM_REG_R0,selected)
   uc.reg_write(UC_ARM_REG_R2,99)
  x.u.hook_add(UC_HOOK_CODE,select,begin=g+0xc2eb4,end=g+0xc2eb4)
  def move(uc,addr,sz,arg):
   # Change hunter coordinates after the snapshot. No ray should follow.
   x.put(pl+64,f32(-1555));x.put(pl+72,f32(297))
  x.u.hook_add(UC_HOOK_CODE,move,begin=g+0x48c4f0,end=g+0x48c4f0)
  for trial,(kind,selected,dx,dz,num,valid) in enumerate([
    (1,pl,0,870,5,True),(1,pl,520,100,3,True),(1,pl,-720,533,5,True),
    (1,pl,-501,-1030,3,True),(1,pl,660,-839,5,True),(1,pl,0,-670,5,True),
    (6,0,650,861,3,True),(1,0,790,271,5,False),(1,pl,0,0,3,False),
    (1,pl,math.nan,200,5,False),(1,pl,0,13000,5,False),(2,0,250,500,3,False)]):
   x.put(rec+0x230,kind+(3<<16));x.put(rec+0x234,5)
   x.put(rec+0x518,int(num==5))
   p0=pl+64 if kind==1 else rec+0x1d0
   x.put(p0,f32(-900));x.put(p0+8,f32(1500))
   start=count();queries=len(looked)
   serial=1200+trial
   step(7,1,serial,72.99)
   assert count()==start and len(looked)==queries
   x.put(p0,f32(source[0]+dx));x.put(p0+8,f32(source[2]+dz))
   action(1,serial,0,73,num)
   step(7,1,serial,89.9)
   assert count()==start+num and len(looked)==queries+(kind==1)
   assert all(x.get(m+GSTATE+off)==0 for off in (20,24,28))
   center=int(math.atan2(dx,dz)*65536/(2*math.pi)) if valid else 4096+32768
   for ray in range(num):
    sh=a+0x90000+8192*(start+ray)
    diff=(x.get(sh+0xfec)-center-(ray-num//2)*3641+32768)%65536-32768
    assert abs(diff)<=1,(trial,ray,diff,center)
   assert x.get(rec+84)==4096
  print('Green selected target. Six hunter vectors, explicit position, lost target, near, NaN, distant and companion paths passed. Single snapshot per fan, no duplicate or actor turn.')
 print('Angle and height checks passed for six tail positions and all 5 fan rays. Additional motion phases passed.')
 print("Green" if green else "Lucent",abi,'byte shell calls passed for missing, successful and failed native requests, timing, charge, guards and duplicate suppression.')
def quills(b):
 x=equipped(b)
 a=s.A;g=s.G;r=s.R;o=s.ACT;p=s.TABLE
 sh=a+0x50000;mgr=a+0x60000;vt=a+0x61000
 x.u.mem_map((g+0x2126a64)&~4095,4096)
 x.put(g+0x2126a64,mgr);x.put(mgr,mgr+0x80);x.put(mgr+0x80+0x38,a+0x62000)
 x.put(g+0x1892550,sh)
 x.put(g+0x1851fe0,a+0x70000)
 x.put(a+0x70000+4*7,o)
 x.stub(g+0x5ceb4,'ldr r0,[r0,r1,lsl #2]')
 x.stub(g+0x152960,'mov r0,r1')
 x.stub(g+0x48c388,'''ldr r3,[r0]
   add r3,r3,#1
   str r3,[r0]
   str r1,[r0,#4]
   add r1,r0,r2,lsl #2
   str r2,[r1,#0x1c]''')
 x.stub(g+0x48c500,'mov r0,#0')
 x.stub(g+0x48c5ec,'mov r0,r7')
 x.stub(a+0x62000,'''str r2,[r0,#4]
    str r3,[r0,#8]
    ldr r1,[r0,#12]
    cmp r1,#0
    moveq r0,r2
    movne r0,#0''')
 x.put(s.REC+0x370,2000);x.put(p,vt);x.put(vt+20,a+0x69000)
 x.stub(a+0x69000,'ldr r0,[r0,#0x20]')
 ids=[411,11,210,98,35,23,146,67]
 tables=[struct.unpack_from('<4I',b,0x181e80+16*i) for i in range(8)]
 for i,(h,n1,n2,qty) in enumerate(tables):
  fid=0x8940+i
  x.put(g+0x1763448+ids[i]*12+8,fid);x.put(g+0x1763448+ids[i]*12+4,0x30100+i*16)
  x.put(g+0x15a0ce0+fid*8,n1);x.put(g+0x15a0ce0+fid*8+4,DEF)
 def active(q,h):
  x.put(s.MGR+0xe0,q);x.put(o+0xb5f0,h);x.put(r,o)
 def frame():
  x.u.reg_write(UC_ARM_REG_R1,0)
  assert x.call(0x181700)==0
 active(11216,37);frame();assert x.get(sh)==0
 active(Q,37);frame();assert x.get(sh)==2
 frame();assert x.get(sh)==2
 for i in range(8):assert x.get(s.M+RAM+4*i)==ids[i]+1
 def begin(id,kind,owner=o):
  x.put(p+4,id);x.put(p+8,kind);x.put(p+12,owner)
  x.u.reg_write(UC_ARM_REG_R1,p)
  x.u.reg_write(UC_ARM_REG_R4,sh)
  assert x.call(0x6d40,sh)==0
  return x.get(p+4)
 def launch(id):
  x.u.reg_write(UC_ARM_REG_R4,sh)
  x.u.reg_write(UC_ARM_REG_R1,id)
  v=x.call(0x6d88,0)
  assert not x.get(s.M+RAM+36)
  return v
 def end():
  x.put(r+16,sh);assert x.call(0x181cd0)==0 and x.get(s.M+RAM+36)==0
 total=0
 for i,(h,n1,n2,qty) in enumerate(tables):
  id=ids[i];sl=sh+28+4*id
  x.put(p+32,0x30100+i*16)
  targets=[({37:11294,45:11293,55:11251,42:11252}[h],n2)]
  if h==37:targets.insert(0,(Q,hashpath(family(i-3))))
  for cache in (0,0x08082000):
   x.put(sl,cache)
   for q,ph in targets:
    active(q,h)
    for j in range(qty):
     assert begin(id,j)==id
     assert x.get(mgr+4)==ph and x.get(mgr+8)==DEF,(q,i,j)
     assert launch(id)==ph and x.get(sl)==cache,(h,j,hex(x.get(sl)))
     end();total+=1
    for bad in (413,0xffffffff):
     assert begin(bad,0)==id and launch(id)==ph
     end()
    assert begin(id,qty)==id and launch(id)==cache
    end()
    x.put(mgr+12,1);assert begin(id,0)==id and launch(id)==cache
    end();x.put(mgr+12,0)
   for q,host in [(11216,37),(0,h),(Q,47),(Q,0x400+h),(11368,h)]:
    active(q,host)
    assert begin(id,0)==id and launch(id)==cache,(h,q)
    end()
 print(total,'ARM shell dispatch checks passed for Lucent, Green, Steel, Rust and Sand with empty and populated caches. Invalid kinds, owners and other quests bypassed.')
def combat(b):
 for green in (True,False):
  for abi in (48,64,0,37):release(b,abi,green)
 quills(b)
if __name__=='__main__':combat(module())

def stock_compare():
 import emc
 stock={(k,t):b for k,t,b in arc((gu/'arc/enemy/em037_00.arc').read_bytes())}
 green={(k,t):b for k,t,b in items(GREEN)}
 row=next(k for k in stock if k[0].endswith('em037_00_cmdtbl'))
 cmds,custom=[emc.parse(a[row])[1] for a in (stock,green)]
 for idx in (27,32,35):
  assert cmds[1][idx]==custom[1][idx] and bytes.fromhex('000701') in cmds[1][idx]
 # Compare native shell and all eight normal/rage ray profiles in the
 # previous green actor with the regular GU reference, not Lucent.
 key='effect/base/em037_00_000_HQ_NOMIP'
 for (k,t),v in stock.items():
  if k.startswith(('shell/','effect/')) and k!=key:assert green[k,t]==v,k
  if k.startswith('shell/') and t!=DEF:assert green[k.replace('em037_00','em037_12'),t]==v,k
 for i,expected in enumerate([-20,0,20,-40,-20,0,20,40]):
  ray=green[family(0,12)+'_sh%03d'%i,0x496f8f22]
  yaw,speed=struct.unpack_from('<ff',ray,56)
  assert yaw==expected and abs(speed-[65,62.4,63.7][i%3])<1e-4
 pix=tex.decode(green[key,TEX]);color=pix[pix[:,:,3]>128,:3].mean(0)
 assert color[1]>1.7*color[0] and color[1]>2.7*color[2]
 print('Green reference. Three 7/1 command entries, eight native profiles, hit data, models and effects checked against regular GU. Green quill mean RGB',color.round(1))
