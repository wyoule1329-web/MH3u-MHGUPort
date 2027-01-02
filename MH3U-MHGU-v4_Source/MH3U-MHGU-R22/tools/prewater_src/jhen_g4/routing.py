"""V2 resource lookup names and per-part Forge Armor visibility."""
from mod import *
import zlib
from catalog import sections
def own(k,h=False):
 return k.replace('em092_00','em092_13' if h else 'em092_12')
def key(k):return zlib.crc32(k.encode())^0xffffffff
def manifest():
 f=dict(sections(v('mhgu_de/dahren_mohran.bin')))['FILE']
 assert up('<II',f)==(0x10f00,60)
 return list(it('<2I',f[212:]))
def replacements(h=False):
 ref=manifest();dah=read(v('arc/enemy/em092_00.arc'))[1]
 d={}
 for j,i in [(0,33),(1,40),(33,214),(34,215),*[(26+r,64+r) for r in range(5)]]:
  k,t,_=dah[i]
  assert ref[j]==(key(k),t)
  d[j]=key(own(k,h))
 return d
def armor_bits():
 from data import db
 bits=[]
 for n in range(5):
  j,ct,*_=db['table'+chr(92)+f'armorCreateA{n:02}'][-1]
  bits.append(4*(j+ct))
 assert bits==[2492,2452,2388,2304,2428]
 return bits
def weapon_bits():
 # The category is Wnn + 7. Each new weapon uses subindex zero.
 from data import db
 from gearinfo import spec
 bits=[0]*15
 for n,_,slot in spec:
  i,num,*_=db['table'+chr(92)+f'weaponCreateW{n:02}'][-1]
  bits[n]=4*(i+num)
 assert sum(b!=0 for b in bits)==7
 return bits
def extend(op,free):
 # file_id_c has validated package and FILE offset by this point.
 # r4 = index in the package, r5 = owner, r8 = path hash, r9 = type.
 # Use a distinct request key, without touching the shared manifest.
 order=(0,1,26,27,28,29,30,33,34)
 new=[replacements(h)[j] for h in (False,True) for j in order]
 op(0x111a0,'mov r2,r8','b #0x178040')
 free(0x178040,'''
  mov r2,r8
  cmp r5,#33
  bne #0x111a4
  cmp r4,#9
  beq #0x179710
  cmp r4,#1
  bls special
  sub r3,r4,#26
  cmp r3,#4
  bls special
  sub r3,r4,#33
  cmp r3,#1
  bhi #0x111a4
 special:
  push {r0,r1,r2,lr}
  bl #0x108c0
  movw r1,#11160
  sub r3,r0,r1
  cmp r3,#1
  pop {r0,r1,r2,lr}
  bhi #0x111a4
  adr r3,paths
  addeq r3,r3,#36
  cmp r4,#1
  subhi ip,r4,#24
  movls ip,r4
  cmp r4,#33
  subhs ip,ip,#2
  ldr r2,[r3,ip,lsl #2]
  b #0x111a4
 paths:
 ''',pk('<18I',*new))
 # Read-only override of the listed-bit query for the appended rows.
 # No saved bits needed for players with pre-v3 materials. GU checks costs.
 op(0x788c,'bl #0x16064','bl #0x178260')
 free(0x178260,'''
  ldr r1,[r0,#4]
  sub r1,r1,#1
  cmp r1,#4
  bhi weapons
  adr r2,first
  ldr r1,[r2,r1,lsl #2]
  ldr r2,[r0,#8]
  sub r2,r2,r1
  bic r2,r2,#4
  cmp r2,#1
  bhi #0x16064
 listed:
  mov r1,#1
  str r1,[r0]
  mov r0,#1
  bx lr
 weapons:
  sub r1,r1,#6
  cmp r1,#14
  bhi #0x16064
  adr r2,first
  add r2,r2,#20
  ldr r1,[r2,r1,lsl #2]
  cmp r1,#0
  beq #0x16064
  ldr r2,[r0,#8]
  cmp r1,r2
  beq listed
  sub r2,r2,r1
  ldr r1,[r0,#4]
  cmp r1,#8
  cmpeq r2,#8
  beq listed
  cmp r1,#8
  cmpne r1,#11
  cmpeq r2,#4
  beq listed
  b #0x16064
 first:
 ''',pk('<20I',*armor_bits(),*weapon_bits()))
