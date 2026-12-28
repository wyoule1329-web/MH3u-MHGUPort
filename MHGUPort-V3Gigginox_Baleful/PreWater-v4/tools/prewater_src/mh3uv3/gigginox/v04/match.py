from paths4 import *
from runtime import asm
def stage():
 q=read((src/qpath).read_bytes())[1]
 d=bytearray(q[1][2])
 # Transfer the Area 6 population as a whole. Reuse one of the two Baggi
 # groups at the nest. The distinct species count must stay within six.
 for room,ix,id in [(5,1,0x1022),(6,0,0x100d),(6,1,0x100d)]:
  o=up('<I',d,8+4*(room-1))[0]
  assert d[o:o+4]==b'ESD\0' and up('<H',d,o+8)==(2,)
  p=o+10+36*ix
  assert up('<HB',d,p)==(id,2) and d[p+5]==room
  wr('<H',d,p,0x102c)
 change(q,1,d)
 save(qpath,q)
def hook():
 # As in PreWater's native small-monster overrides, preserve the small
 # registry and use the variant only while building the enemy ARC path.
 d=bytearray((src/ns).read_bytes())
 def patch(p,old,new):
  assert len(old)==len(new)and d[256+p:256+p+len(new)]==old
  d[256+p:256+p+len(new)]=new
 code=asm(0x1767a0,'''
   movw r3,#11162
   cmp r0,r3
   movweq r3,#0x102c
   cmpeq r2,r3
   beq #0x180724
   b #0x176d00
 ''')
 patch(0x1767a0,bytes(len(code)),code)
 patch(0x182a60,asm(0x182a60,'b #0x176d00'),asm(0x182a60,'b #0x1767a0'))
 # Only announce Giggi when a 102c name is queried in this encounter.
 code=asm(0x1767c0,'''
  push {r0,r1,r2,lr}
  ldrh r1,[r0,#4]
  movw r2,#0x102c
  cmp r1,r2
  bne other
  bl #0x108c0
  movw r2,#11162
  cmp r0,r2
  bne other
  pop {r0,r1,r2,lr}
  movw r2,#301
  b #0x17fc48
 other:
  pop {r0,r1,r2,lr}
  b #0x177500
 ''')
 patch(0x1767c0,bytes(len(code)),code)
 patch(0x17fc00,asm(0x17fc00,'b #0x177500'),asm(0x17fc00,'b #0x1767c0'))
 assert d[160:192]==hashlib.sha256((src/ns).read_bytes()[256:0x184100]).digest()
 d[160:192]=hashlib.sha256(d[256:0x184100]).digest()
 emit(ns,d)
def message():
 from catalog import sections,tables,U,S
 # Extend only the last monsterName span. All prior IDs stay fixed.
 d=bytearray((src/namespath).read_bytes())
 tail=32+(up('<H',d,6)[0]-1)*12
 kind,off,n=up('<4sII',d,tail);assert kind==b'TXTA' and off+n==len(d)
 payload=bytearray(d[off:])
 for j in range(U(payload)):
  p=4+16*j;k,ix,count,ptr=up('<4I',payload,p)
  if S(payload,k)!='monsterName':continue
  assert ix==300 and count==1
  a=up('<7I',payload,ptr);assert all(S(payload,x)=='Gigginox' for x in a)
  b=len(payload);payload+=b'Giggi'+bytes(3)
  wr('<2I',payload,p+8,2,len(payload))
  payload+=pack('<14I',*(x for u in a for x in (u,b)))
  break
 else:raise AssertionError('Missing Gigginox name')
 d[off:]=payload;wr('<I',d,tail+8,len(payload))
 emit(namespath,d)
if __name__=='__main__':stage();hook();message()
