from base import *
from runtime import relative
from fix import BOSSES
from test import setup,initSprite,NOTE
from verify import paths,records
from lease import *
SCREEN=0x2504e0
SPECIAL={11369:31,11294:31,11293:36,11251:42,11252:125,11276:228,11277:39}
REG=0x1bce9c
PORTRAITS=0x177600
def route_rows():
 from lease import engine,M
 x=engine()
 def icon(i):return x.get(M+REG+4*i)
 rows={}
 for i in range(44):
  a=M+0x1b99dc+i*208
  if not x.get(a+128):continue
  q=x.get(a+20)
  idx=x.get(a+8)&65535
  rows[q]=(idx,icon(idx),icon(137+i))
 assert len(rows)==33
 for q,host,key,cell in BOSSES:
  if q not in SPECIAL: assert rows[q][2]==196+cell;continue
  idx,=[i for i in range(181) if icon(i)==SPECIAL[q]]
  rows[q]=(idx,icon(idx),196+cell)
 assert len(rows)==40
 return rows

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
