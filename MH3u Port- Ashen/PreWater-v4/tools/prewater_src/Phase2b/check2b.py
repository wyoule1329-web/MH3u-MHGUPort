from module2b import *
import test as t
from test import setup,lookup,initSprite,sheet,SHIFT,RESULT,NOTE,registry,tile,error,icon
from verify import paths,records
from lease import *
from combat import combat
import numpy as np
def updated(b):
 x=setup(b);old=setup(core)
 # Off-screen helper equivalent to a result subview with no known
 # vtable and a caller outside 0x38xxxx/0x3cxxxx.
 for q,host,key,cell in BOSSES:
  idx,prev,expected=route_rows()[q]
  assert lookup(old,host,idx,q,0x601234)==prev,(q,idx)
  assert lookup(x,host,idx,q,0x601234)==expected
  assert lookup(x,host+0x10000,idx,q,0x601234)==expected
  assert lookup(x,host,idx,0,0x601234)==prev
  assert lookup(x,host,idx,q,NOTE)==prev
  assert initSprite(old)(q,prev,0x601234)==prev
  assert initSprite(x)(q,prev,0x601234)==expected
  assert initSprite(x)(q,prev,NOTE)==prev
 print('Reproduced the old missed helper path for 11 custom hunts and tested both ID and final sprite binding.')
def frame_test(b):
 # Run the real result constructor, frame and its callback. Instrument
 # native GU update as a consumer of the table, getter and sprite setter.
 x=setup(b)
 bind=initSprite(x)
 ui=A+0x50000
 msg=A+0x78000
 x.put(G+0x188c670,A+0xd0000)
 x.put(M+x.get(M+0x48ef0)+0x48ea8+8,1)
 x.stub(M+0x49538,'nop')
 x.put(R+28,G+0x56a760) # shared helper outside recognized result regions
 x.stub(G+0x384848,relative('r3',G+0x384848,msg)+'''
 push {r4,lr}
 mov r4,r3
 ldr r2,[r4]
 ldr r1,[r2]
 str r1,[r4,#4]
 ldr r2,[r4,#8]
 ldr r1,[r2]
 str r1,[r4,#12]
 ldr r0,[r4,#16]
 movw ip,#0x200
 movt ip,#0x418
 blx ip
 pop {r4,pc}
 ''')
 prev=bytes(x.u.mem_read(M+REG,4*181))
 for q,(idx,prior,want) in route_rows().items():
  assert bind(0,prior,NOTE)==prior
  x.put(MGR+0xe0,q)
  x.put(msg, M+REG+4*idx);x.put(msg+8,M+SCREEN);x.put(msg+16,R)
  x.put(msg+4,0xffffffff);x.put(msg+12,0xffffffff)
  x.put(A+0x70,G+0x175332c)
  x.call(0x48ea4,A+0x70)
  assert x.get(A+0x70)==M+0x22f518
  assert x.get(M+SCREEN+4)==q
  # Quest object has gone away before the size screen.
  x.put(MGR+0xe0,0)
  x.put(ui+0x3c,11);x.put(ui+0x44,2)
  x.put(R+12,prior);x.put(R+28,G+0x56a760)
  x.call(0x48ff4,ui)
  assert x.get(msg+4)==want and x.get(msg+12)==q,(q,x.get(msg+4),x.get(msg+12),want)
  assert x.get(R+12)==want,(q,x.get(R+12),want)
  assert x.get(M+SCREEN)==0 and x.u.mem_read(M+REG,4*181)==prev
  assert bind(0,prior,NOTE)==prior
  x.put(R, s_act);x.call(0x178a00);x.put(R,ui)
  assert x.get(M+SCREEN+4)==0
 print('40 reference hunts. Real result callback with mocked GU update and empty quest manager. All sprites and direct reads matched. All 181 indices restored after each update.')
s_act=A+0x10000
def results(b,art,verified):
 x=setup(b);v=setup(core)
 assert lookup(v,37,31,11369)==233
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
 assert bnd(11369,31,0x601234)==233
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
 print('40 size-bearing entries, all seven borrowed Wroggi slot choices, sprite binding, Notes and HUD controls passed.')
 return verified
def check(b):
 paths(b);records(b)
 art={sheet(k):get(sheet(k)) for k in ('hd','sd')}
 verified=results(b,art,registry(b,art))
 assert {q:s for n,q,s in verified}=={q:row[-1]for q,row in route_rows().items()}
 updated(b);frame_test(b);combat(b)
 return verified
if __name__=='__main__':check(module())
