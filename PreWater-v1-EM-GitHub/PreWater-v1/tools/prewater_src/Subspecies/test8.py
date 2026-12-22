from runtime8 import *
import test7
from unicorn.arm_const import *
from collections import Counter
def assets(h,d):
 new=list(arc(d));old=cur(h);base=stock(h)
 seen=set(); local=set();count=0;holes=0
 data={(n,t):b for n,t,b in new}
 for (n,t,b),(n0,t0,x) in zip(new,old):
  assert (n,t)==(n0,t0)
  if not n.startswith('shell/'):assert b==x
  else:
   assert b==next(blob for name,ty,blob in base if name==n and ty==t)
   if t!=DEF:assert data[priv(h,n),t]==x
 for n,t,b in new:
  if t==0x73850d05:assert set(struct.iter_unpack('<II',b[12:]))<=seen
  if t==DEF and '_12_'in n:
   k=int(n[-2:]);assert n==priv(h,stem(h,k))
   check=inspectdef(b)[1]
   for j,row in enumerate(check):
    assert len(row)==274
    assert all(a in row for a in (b'_ef',b'_sh',b'_snd',b'_hit'))
    oldrows=inspectdef(data[stem(h,k),t])[1]
    source=MISSING.get((h,k),{}).get(j,j)
    assert privbytes(h,oldrows[source][4:])==row[4:]
    holes+=int(j!=source)
   count+=len(check)
   for kind,path in re.findall(rb'\x02(?!null)(\w+)\0([\w\\]+)\0',b):
    path=path.decode().replace(chr(92),'/')
    tp={b'rShellEffectParam':0x1eb12c38,b'rFreeUseParam':0x496f8f22,b'rProofEffectList':0x5a525c16,b'rFestaPelTiedSe':0x4541367c,b'rHitDataShell':0x4eb68cee,b'rHitSize':0x5653c1b0,b'rBodyData':0x1ac7b52d}[kind]
    assert (hashpath(path),tp) in seen,(kind,path)
    if path.startswith('shell/'):assert '_12_'in path
   if k in (0,32):
    hds=data[n+'_hitdata',0x4eb68cee]
    if h==37:assert hds[27]==100 and f.h(hds,20)==60
    else:assert hds[33]==4 and hds[40]==60 and hds[44]==8
   local.add(hashpath(n))
  seen.add((hashpath(n),t))
 assert local=={crc(h,k)[1]for k in FAMS[h]}
 print(h,'verified projectile kinds',count,'of which',holes,'had blank slots. All component paths and hit properties resolved.')
def run(b):
 x=test7.equipped(b)
 a=s.A;g=s.G;r=s.R;o=s.ACT;p=s.TABLE;defs=a+0x80000
 sh=a+0x50000;mgr=a+0x60000;vt=a+0x61000
 x.u.mem_map((g+0x2126a64)&~4095,4096)
 x.put(g+0x2126a64,mgr);x.put(mgr,mgr+0x80);x.put(mgr+0x80+0x38,a+0x62000)
 x.put(g+MGR,sh)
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
 ids=[411,11,210,98,35]
 for i,(h,k) in enumerate(FAMS8):
  fid=0x8940+i
  x.put(g+SHT+ids[i]*12+8,fid);x.put(g+SHT+ids[i]*12+4,0x30100+i*16)
  x.put(g+FID+fid*8,crc(h,k)[0]);x.put(g+FID+fid*8+4,DEF)
 def active(q,h):
  x.put(s.MGR+0xe0,q);x.put(o+0xb5f0,h);x.put(r,o)
 def frame():
  x.u.reg_write(UC_ARM_REG_R1,0)
  assert x.call(0x181700)==0
 active(11303,45);frame();assert x.get(sh)==0
 active(STEEL,45);frame()
 assert x.get(sh)==3 and x.get(sh+4)==o,(x.get(sh),x.get(s.M+RAM+20))
 frame();assert x.get(sh)==3
 active(GREEN,37);frame();assert x.get(sh)==5;frame();assert x.get(sh)==5
 for i in range(5):assert x.get(s.M+RAM+4*i)==ids[i]+1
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
  assert not x.get(s.M+RAM+24)
  return v
 def end():
  x.put(r+16,sh);assert x.call(0x181cd0)==0 and x.get(s.M+RAM+24)==0
 total=0
 for i,(h,k) in enumerate(FAMS8):
  id=ids[i];ph=crc(h,k)[1];sl=sh+28+4*id
  x.put(p+32,0x30100+i*16)
  for cache in (0,0x08082000):
   x.put(sl,cache)
   for j in range(KIND[h,k]):
    active(HOSTS[h],h)
    assert begin(id,j)==id
    assert x.get(mgr+4)==ph and x.get(mgr+8)==DEF
    assert launch(id)==ph and x.get(sl)==cache,(h,j,hex(x.get(sl)))
    end();total+=1
   for bad in (413,0xffffffff):
    assert begin(bad,0)==id and launch(id)==ph
    end()
   for q,host in [(11268,45),(11369,37),(0,h),(HOSTS[h],47),(HOSTS[h],0x400+h),(HOSTS[82-h],h)]:
    active(q,host)
    assert begin(id,0)==id and launch(id)==cache,(h,q)
    end()
   active(HOSTS[h],h)
   assert begin(id,KIND[h,k])==id and launch(id)==cache
   assert begin(id,0,0)==id and launch(id)==cache
   assert begin(id,0,o+40)==id and launch(id)==cache
   assert begin(id,0)==id;end()
   assert launch(id)==cache
   x.put(mgr+12,1)
   assert begin(id,0)==id and launch(id)==cache
   x.put(mgr+12,0)
   assert begin(id,0)==id; assert begin(id,0,0)==id and launch(id)==cache
   j=(i+1)%5;other=ids[j]
   assert begin(id,0)==id and launch(other)==x.get(sh+28+4*other)
   assert begin(413,KIND[h,k])==413
   end()
 print('ARM launch and read cases',total,'plus preload, sentinel, abort, cache preservation, GU, Deviant, Lucent, unrelated owner and missing file tests')
if __name__=='__main__':
 run(module8())
 for h in HOSTS:assets(h,build(h))
