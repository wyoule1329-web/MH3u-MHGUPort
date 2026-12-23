"""Run the compiled V2/Phase 2 ARM paths against mocked GU services."""
from fix import *
from lease import *
from portraits import icon,tile,error,sheet
import tomllib
import numpy as np
SHIFT=M-G
RESULT=0x388ee8
NOTE=0x560058
def setup(b):
 x=engine(b)
 raw=get(IPS);off=5
 assert raw[:5]==b'IPS32'
 while off<len(raw)-4:
  a,n=struct.unpack_from('>IH',raw,off);off+=6
  if a==0x560da4:
   x.u.mem_write(G+0x560ca4,raw[off:off+n])
   break
  off+=n
 else:raise AssertionError('missing icon hook')
 # Stub GU's ID to index service only, retaining the reg_icon lookup and lease logic.
 x.stub(G+0x50b64,'movw r1,#0\nmovt r1,#0x808\nstr r0,[r1,#4]\nldr r0,[r1]')
 x.stub(G+0x3b2174,'str r1,[r4,#4]\n mov r0,#1')
 return x
def lookup(x,key,index,q,caller=RESULT):
 a=A+0x80000
 x.put(a,index);x.put(a+4,0xffffffff);x.put(MGR+0xe0,q)
 x.u.reg_write(UC_ARM_REG_R1,key)
 end=G+caller
 sp=A+0x1f0000
 x.u.reg_write(UC_ARM_REG_LR,end)
 x.u.reg_write(UC_ARM_REG_SP,sp)
 x.u.reg_write(UC_ARM_REG_R0,R)
 x.u.emu_start(G+0x560ca4,end,count=2000)
 assert x.u.reg_read(UC_ARM_REG_PC)==end and x.u.reg_read(UC_ARM_REG_SP)==sp
 assert x.get(a+4) in (key,0xffffffff)
 return x.u.reg_read(UC_ARM_REG_R0)
def initSprite(x):
 ui,gui,objs,obj,kinds,spr,tab,entry,ids,atlas=range(A+0x50000,A+0x5a000,0x1000)
 for addr,value in [(R,ui),(R+4,0),(R+8,0),(R+72,ids),(ui+0x24,gui),
                   (gui+0x298,1),(gui+0xf8,objs),(objs,obj),(obj+0xd8,kinds),
                   (kinds,spr),(spr+0x78,tab),(entry+0x28,tab)]:
  x.put(addr,value)
 for addr,v in [(G+0xb80fd0,entry),(M+0x1c33c,atlas)]:
  x.stub(addr,f'movw r0,#{v&65535}\nmovt r0,#{v>>16}')
 def bind(q,idx,caller=RESULT,pair=(5,6)):
  x.put(ids,pair[0]);x.put(ids+4,pair[1]);x.put(MGR+0xe0,q)
  x.put(R+12,idx);x.put(R+28,G+caller);x.put(spr+0x104,0)
  assert x.call(0x180200)==0
  got=x.get(R+12)
  if got>=196:
   assert x.get(spr+0x100)>>16==0x4d48 and x.get(x.get(spr+0x104)+0x28)==atlas
  else:assert x.get(spr+0x104)==0
  return got
 return bind
def registry(b,art):
 x=setup(b);v=setup(core)
 registered=tomllib.loads((project/'allocations.toml').read_text(encoding='utf-8'))['monster']
 spec={r['name']:r for r in registered}
 sheets=[tex.decode(art[sheet(s)]) for s in ('hd','sd')]
 verified=[]
 for i in range(181):
  assert lookup(x,i,i,0)==x.get(M+0x1bce9c+i*4)
 for i in range(44):
  a=M+0x1b99dc+i*208
  name=bytes(x.u.mem_read(x.get(a),55)).split(b'\0')[0].decode()
  key=x.get(a+4)&65535;idx=x.get(a+6)&65535
  q=x.get(a+20)
  slot_icon=x.get(M+0x1bce9c+4*idx)
  assert idx==137+i
  if name in spec:
   expected=spec[name].get('ui_icon',x.get(M+0x1bce9c+4*(x.get(a+8)&65535)))
   if name=='delex': # V2 moved Delex to cell 36, reserving 32 for Great Baggi.
    assert key==0x1031 and expected==228 and not x.get(a+128)
    expected=232
   assert slot_icon==expected,(name,slot_icon,expected)
  else:assert i>=40 and slot_icon==get(qdata(q))[214]-4
  assert lookup(x,key,idx,q)==slot_icon,(i,name)
  assert lookup(x,key,idx,q,NOTE)==slot_icon
  if slot_icon>=196:
   c=slot_icon-196
   p,r=(tile(s,c) for s in sheets)
   assert np.mean(p[:,:,3]>127)>.05 and error(p,r)<.07,(name,error(p,r))
  if not x.get(a+128):continue
  saved=issue(x,i,q); original=issue(v,i,q)
  assert saved==original and 105<=saved<=111
  expected=x.get(M+0x1bce9c+idx*4)
  actual=lookup(x,0x1064+saved-105,saved,q)
  assert actual==expected,(name,i,saved,actual,expected)
  assert lookup(v,0x1064+saved-105,saved,q)==actual
  assert x.u.mem_read(a+128,16)==v.u.mem_read(a+128,16)
  verified.append((name,q,actual))
 assert len(verified)==33
 print('All 181 registry indices and 44 added actor entries verified, including 33 size-bearing registry entries with fixed and leased slot handling.')
 return verified

def results(b,art,verified):
 x=setup(b);v=setup(core)
 assert lookup(v,37,31,11369)==31
 assert lookup(x,37,31,11369)==233
 assert lookup(x,37,31,11294)==239
 assert lookup(x,0x225,31,11369)==233
 assert lookup(x,37,31,11293)==31
 assert lookup(x,37,31,0)==31
 bnd=initSprite(x)
 oldbind=initSprite(v)
 pairs={11156:70,11158:126,11295:40,11299:38,11369:31,11276:228,11277:39,11293:36,11294:31,11251:42,11252:125}
 byQuest={11369:'lucent_nargacuga',11276:'great_wroggi',11277:'purple_ludroth',11293:'steel_uragaan',11294:'green_nargacuga',11251:'rust_duramboros',11252:'sand_barioth'}
 image=tex.decode(art[sheet('hd')])
 for q,host,alias,cell in BOSSES:
  want=196+cell
  idx=next((i for i in range(181) if x.get(M+0x1bce9c+i*4)==pairs[q]),0)
  assert lookup(x,host,idx,q)==want,(q,host)
  assert lookup(x,host,idx,q,0x3c7034)==want
  assert lookup(x,host,idx,q,NOTE)==lookup(v,host,idx,q,NOTE)
  assert lookup(x,host,idx,0)==lookup(v,host,idx,0)
  assert bnd(q,pairs[q])==want and bnd(q,want)==want
  if q==11252:assert bnd(q,123)==want
  for caller,tab in [(NOTE,(3,4)),(0x61a994,(2,7)),(0x613318,(4,5))]:
   assert bnd(q,pairs[q],caller,tab)==oldbind(q,pairs[q],caller,tab)
  if q in byQuest:
   name=byQuest[q]
   assert lookup(x,alias,0,q,NOTE) in (want,237)
   assert error(tile(image,cell),icon(name.title()))<.035,(q,name)
   verified.append((name,q,want))
 assert len({r[0]for r in verified})==40
 # Verify the V2 constructor copy and a helper outside uUIResult.
 ui=A+0x50000
 ok=x.get(M+0x48ea4+8+0x44)+0x48ea8+8
 x.put(M+ok,1);x.put(A+0x78,G+0x175332c)
 x.call(0x48ea4,A+0x78)
 assert x.get(A+0x78)==M+0x22f518
 for vt in [G+0x175332c,M+0x22f518]:
  x.put(ui,vt)
  for q in pairs:
   assert bnd(q,pairs[q],0x601234)==next(196+c for j,_,_,c in BOSSES if q==j)
 x.put(ui,0)
 assert bnd(11369,31,0x601234)==31
 for slot in range(7):
  x.u.mem_write(M+0x1b1cb0+slot,b'\x28')
  assert lookup(x,0x1064+slot,105+slot,11276)==234
  x.u.mem_write(M+0x1b1cb0+slot,b'\x29')
  assert lookup(x,0x1064+slot,105+slot,11276)==x.get(M+0x1bce9c+4*(105+slot))
 for slot in [a[2] for a in verified]:assert bnd(0,slot)==slot
 assert lookup(x,0x255,177,11276)==234
 assert lookup(x,0x255,177,11156)==228
 x.put(G+0x188ad90+0xa8,A+0x62000)
 for q in (11369,11294):
  x.put(A+0x62000+0xd68,q)
  assert lookup(x,37,31,11156)==(233 if q==11369 else 239)
 print('Reproduced the V2 Lucent mismatch and verified the fix. 40 size-bearing entries, all seven borrowed Wroggi slot choices, sprite binding, Notes and HUD controls passed.')
 return verified
if __name__=='__main__':
 from portraits import pictures
 b=module(); p=pictures()
 results(b,p,registry(b,p))
