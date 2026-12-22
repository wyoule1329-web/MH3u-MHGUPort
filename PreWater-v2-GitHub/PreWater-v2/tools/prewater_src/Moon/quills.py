from fight import *
RAM=0x250440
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
if __name__=='__main__':quills(plugin())
