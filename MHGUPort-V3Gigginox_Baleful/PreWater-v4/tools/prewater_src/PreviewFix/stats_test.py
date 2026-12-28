from records import *
USER=s.A+0x90000
STORE=USER+0x3900
SZ=0xaf8
QEND=s.G+0x38da64
def bench(b):
 x=s.Sim(b)
 x.put(s.G+0x1897f78,USER)
 assert x.get(s.M+0x1bd454)==s.M+0x1b1000
 assert x.get(s.M+0x1b1000)==s.G
 assert (x.get(s.M+0x1b99dc+40*208+4)&65535)==597
 return x
def call(x,i,who,arg=0,q=0,lr=0,expect=1):
 x.put(s.R,USER+0x72c);x.put(s.R+4,who);x.put(s.R+8,arg)
 x.put(s.R+28,lr);x.put(s.MGR+0xe0,q)
 dest=ENTRY+20*i
 assert x.get(s.M+SITES[i][0])==int.from_bytes(asm(SITES[i][0],f'bl {dest}'),'little')
 out=x.call(dest)
 assert out==expect,(hex(who),i,arg,q,out)
 return x.get(s.R)
def rec(x,key):
 return tuple(call(x,i,key,t) for i,t in [(0,0),(1,0),(2,0),(3,0),(3,1)])
def ck(b):
 h=2166136261
 for v in b:h=((h^v)*16777619)&0xffffffff
 return h
def read(x):
 buf=bytes(x.u.mem_read(STORE,SZ))
 assert buf[:4]==b'MH4S' and f.h(buf,4)==2 and f.h(buf,6)<=232,buf[:16].hex()
 assert f.u(buf,8)==ck(buf[4:8]+buf[12:16+f.h(buf,6)*12]),buf[:32].hex()
 return list(struct.iter_unpack('<6H',buf[16:16+f.h(buf,6)*12]))
if __name__=='__main__':
 b=build()
 x=bench(b)
 print(rec(x,0xd25))
 for i,a in [(4,1),(5,2),(7,94),(6,113)]:
  print(call(x,i,37,a,11369),read(x))
 print(rec(x,0xd25),rec(x,0xc25))
def sample_store(entries,gen=7,version=2):
 b=bytearray(SZ);b[:4]=b'MH4S'
 struct.pack_into('<HHII',b,4,version,len(entries),0,gen)
 for i,r in enumerate(entries):struct.pack_into('<6H',b,16+12*i,*r)
 struct.pack_into('<I',b,8,ck(b[4:8]+b[12 if version==2 else 16:16+len(entries)*12]))
 return bytes(b)
def verify(b):
 # Exercise the same store after a load, with unrelated DE records.
 x=bench(b)
 assert not set(KEYS)&{x.get(s.M+0x1b99e0+208*i)&0xffff for i in range(44)}
 prior=[(0x255,8,9,85,120,0),(0x59,37,4,83,140,0)]
 x.u.mem_write(STORE,sample_store(prior))
 saved=bytes(x.u.mem_read(STORE,SZ))
 assert all(rec(x,k)==(0,)*5 for k in KEYS)
 assert x.u.mem_read(STORE,SZ)==saved
 before=bytes((j*7)%256 for j in range(0x800))
 x.u.mem_write(USER+0x72c,before)
 x.u.mem_write(STORE-4,b'left');x.u.mem_write(STORE+SZ,b'over')
 expected={}
 for i,(q,host,alias) in enumerate(TARGETS):
  if alias in expected:continue
  if alias==0xd55:
   x.u.mem_write(s.M+0x1b1cb0,b'\xff'*4+b'\x28\xff\xff')
   host=0x1068
  assert call(x,3,host,1,q,QEND)==0
  call(x,4,host,i+2,q);read(x)
  if host!=0x1022:call(x,5,host,1,q)
  if host!=0x1022:
   assert call(x,6,host,110+i,q)==1
   assert call(x,7,host,91-i,q)==1
   assert call(x,6,host,108+i,q)==0
   assert call(x,7,host,93-i,q)==0
   assert call(x,7,host,0,q)==0
   assert call(x,3,host,0,q,QEND)==91-i and call(x,3,host,1,q,QEND)==110+i
   expected[alias]=(i+3,i+2,1,91-i,110+i)
  else:expected[alias]=(i+2,i+2,0,0,0)
  assert read(x)[:2]==prior
  for k in KEYS:assert rec(x,k)==expected.get(k,(0,)*5),(hex(k),rec(x,k),expected.get(k))
 assert len(read(x))==len(prior)+8 and f.u(x.u.mem_read(STORE,16),12)==7
 assert x.u.mem_read(USER+0x72c,len(before))==before and x.u.mem_read(STORE-4,4)==b'left' and x.u.mem_read(STORE+SZ,4)==b'over'
 print('8 separate records, native tallies, two prior DE records, migration level and boundaries checked')
 # A fresh runtime and two simultaneously loaded player buffers.
 y=bench(b);y.u.mem_write(STORE,bytes(x.u.mem_read(STORE,SZ)))
 assert {k:rec(y,k)for k in KEYS}==expected
 y.put(s.G+0x1897f78,USER+0x10000)
 assert all(rec(y,k)==(0,)*5 for k in KEYS)
 call(y,4,37,2,11294)
 assert rec(y,0xc25)==(2,2,0,0,0)and rec(y,0xd25)==(0,)*5
 y.put(s.G+0x1897f78,USER)
 assert {k:rec(y,k)for k in KEYS}==expected
 call(y,4,0x1022,1,11197);assert rec(y,0x1d22)[1]==expected[0x1d22][1]+1
 assert call(y,7,37,72,11369)==1 and call(y,6,37,142,11369)==1
 assert rec(y,0xd25)[3:]==(72,142)and rec(y,0xc25)==expected[0xc25]
 y.put(s.G+0x188ad90+0xa8,s.A+0x70000);y.put(s.A+0x70000+0xd68,11369)
 call(y,4,37,9999,11294)
 assert rec(y,0xd25)[:2]==(9999,9999) and rec(y,0xc25)==expected[0xc25]
 read(y)
 print('Save buffer reload, character isolation, live quest priority, record comparisons and caps passed')
 # Normal records never redirect, even with a stale quest ID on the Notes page.
 x=bench(b)
 for ident in (37,47,42,45,55,0x1022):
  for i in range(4):call(x,i,ident,1,11369,0,0)
  for i in range(4,8):call(x,i,ident,1,11216,0,0)
 for q,host,alias in TARGETS:
  for i in range(4,8):call(x,i,31,1,q,0,0)
 assert x.u.mem_read(STORE,SZ)==bytes(SZ)
 # If DE is using a dummy slot for another monster, defer to its original writer.
 x.u.mem_write(s.M+0x1b1cb0,b'\xff'*7)
 call(x,4,0x1068,1,11276,0,0)
 x.u.mem_write(s.M+0x1b1cb0+4,b'\x28')
 call(x,4,0x1068,4,11156)
 assert read(x)==[(597,4,0,0,0,0)] and rec(x,0xd55)==(0,)*5
 call(x,4,0x1068,1,11276)
 assert read(x)==[(597,4,0,0,0,0),(0xd55,1,0,0,0,0)]
 print('Base species pass through. Separate Great Baggi and Great Wroggi lease paths verified')
 for invalid in (b'DATA'+bytes(SZ-4),b'MH4S'+bytes(SZ-4),sample_store([(j+1,1,0,90,100,0)for j in range(232)]),sample_store(prior)[:16]+bytes(SZ-16)):
  x.u.mem_write(STORE,invalid)
  for i in range(4,8):call(x,i,37,1,11369)
  assert rec(x,0xd25)==(0,)*5 and x.u.mem_read(STORE,SZ)==invalid
 x.u.mem_write(STORE,sample_store(prior,0,1))
 call(x,4,37,2,11369)
 assert read(x)==prior+[(0xd25,2,0,0,0,0)]
 x.put(s.G+0x1897f78,0)
 assert rec(x,0xd25)==(0,)*5
 for i in range(4,8):call(x,i,37,1,11369)
 assert read(x)==prior+[(0xd25,2,0,0,0,0)]
 print('Empty, full, foreign, legacy, damaged and unloaded character cases passed')
def hooks(b):
 # Test the actual game-entry trampolines including the saved register
 # frame and the VFP prologue, not only the patch's internal call ABI.
 from unicorn.arm_const import UC_ARM_REG_R1,UC_ARM_REG_R2
 x=test7.equipped(b);x.put(s.G+0x1897f78,USER)
 def thru(i,id,arg,q):
  x.put(s.MGR+0xe0,q)
  x.u.reg_write(UC_ARM_REG_R1,id)
  x.u.reg_write(UC_ARM_REG_R2,arg)
  return x.call(SITES[i][0]-12,USER+0x72c)
 for j,(quest,h,k) in enumerate(TARGETS[:7]):
  if h==597:
   h=0x1064;x.u.mem_write(s.M+0x1b1cb0,b'\x28')
  thru(4,h,j+1,quest);thru(5,h,1,quest)
  assert thru(6,h,j+110,quest)==1
  assert thru(7,h,95-j,quest)==1
  assert thru(7,h,95-j,quest)==0
 for j,(quest,h,k) in enumerate(TARGETS[:7]):
  assert [thru(i,k,0,0)for i in range(4)]+[thru(3,k,1,0)]==[j+2,j+1,1,95-j,j+110]
 assert len(read(x))==7
 print('All seven large monsters, real ARM hook frames and owners verified')
