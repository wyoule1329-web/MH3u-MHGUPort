"""Quest-scoped behavior on the PreWater v4 build installed by Gigginox v4."""
from paths4 import *
from runtime import asm
def callgame(addr):
 return f"""movw ip,#{addr&65535}
 movt ip,#{addr>>16}
 add ip,ip,r8
 blx ip"""
# Load the relocated main address via the same GOT word used by port_quest_id.
def mainaddress():
 return f"""ldr r8,got
 resolve:
 ldr r8,[pc,r8]
 ldr r8,[r8]"""
def buildcode(d):
 def setat(a,old,new):
  assert len(old)==len(new) and bytes(d[a+256:a+256+len(old)])==old,hex(a)
  d[a+256:a+256+len(old)]=new
 def redirect(a,b,c):setat(a,asm(a,f'bl #{b}'),asm(a,f'bl #{c}'))
 def block(a,end,s):
  data=bytearray(asm(a,s))
  marker=pack('<I',0x55545741)
  if marker in data:
   pos=data.index(asm(0,'ldr r8,[pc,r8]'))
   wr('<I',data,data.index(marker),0x1bd454-a-pos-8)
  assert a+len(data)<=end,(hex(a),len(data))
  setat(a,bytes(len(data)),data)
  print('Behavior',hex(a),len(data),'bytes')
 # Inside the engine hunt tally, register r4 holds the actor and r5 the quest.
 # The physical ID must remain valid for the resident registry and save code.
 # Only bind the targeted hunt in this quest. Exclude break events and failure.
 def guard(skip):
  return f"""
  ldr r1,[r0,#20]
  cmp r1,#0
  beq {skip}
  ldr r2,[r1,#0xe0]
  movw r3,#11162
  cmp r2,r3
  bne {skip}
  ldr r2,[r0,#92]
  cmp r2,#1
  bhi {skip}
  ldrh r2,[r0,#16]
  cmp r2,#3
  movwne r3,#3075
  cmpne r2,r3
  bne {skip}
  ldrh r3,[r1,#0xf0]
  cmp r3,#3
  movwne ip,#3075
  cmpne r3,ip
  bne {skip}
  ldrb r3,[r1,#0x50]
  sub r3,r3,#3
  cmp r3,#6
  bls {skip}
  ldr r3,[r1,#0xec]
  and ip,r3,#0xe9
  cmp ip,#9
  bne {skip}
  """
 redirect(0x83c,0xe3ac,0x175e00)
 block(0x175e00,0x175f00,guard('other')+'''
  strh r2,[r1,#0xf0]
  cmp r2,#3
  beq other
  push {r4,r5,r8,lr}
  mov r4,r0
  '''+mainaddress()+'''
  mov r0,#3
  '''+callgame(0x50b64)+'''
  cmp r0,#137
  strlo r0,[r4]
  mov r0,r4
  pop {r4,r5,r8,lr}
 other:
  b #0xe3ac
 got:
  .word 0x55545741
 ''')
 # Immediately before GU checks completion. If already credited, do nothing.
 redirect(0x434c,0xa0350,0x175f00)
 block(0x175f00,0x176000,guard('other')+'''
  orr r3,r3,#0x20
  str r3,[r1,#0xec]
 other:
  b #0xa0350
 ''')
 # This name-index call can come from the quest menu as well as the HUD.
 redirect(0x1d78,0x179000,0x176b40)
 block(0x176b40,0x176c00,'''
  ldrh r1,[r0,#4]
  cmp r1,#3
  bne #0x179000
  push {r4,lr}
  mov r4,r0
  bl #0x108c0
  movw r2,#11162
  cmp r0,r2
  mov r0,r4
  pop {r4,lr}
  bne #0x179000
  movw r2,#300
  b #0x17fc48
 ''')
 # The existing Khezu dispatch entry runs before the current action every frame.
 # Return 0 through the original handler, allowing normal motion and AI updates.
 # Separate skin geometry uses the actual state byte (0,1,2 = calm,rage,tired).
 # Only one mesh is selected for each pair, keep the host's part break switches.
 redirect(0x497c,0xb973c,0x175b20)
 block(0x175b20,0x176000,'''
  ldr r1,[r0]
  cmp r1,#0
  beq #0xb973c
  movw r2,#0xb5f0
  ldrh r1,[r1,r2]
  cmp r1,#3
  movwne r2,#3075
  cmpne r1,r2
  bne #0xb973c
  push {r4,r5,r6,r7,r8,r9,r10,lr}
  mov r4,r0
  bl #0x108c0
  movw r1,#11162
  cmp r0,r1
  bne done
  ldr r5,[r4]
  movw r2,#0x1428
  ldr r6,[r5,r2]
  cmp r6,#0
  beq done
  ldrb r2,[r6,#0x518]
  ldr r1,[r5,#0x110]
  bic r1,r1,#0x10000
  bic r1,r1,#1
  cmp r2,#1
  orreq r1,r1,#0x10000
  orrne r1,r1,#1
  tst r1,#2
  bicne r1,r1,#8
  orreq r1,r1,#8
  tst r1,#0x40
  bicne r1,r1,#0x100
  orreq r1,r1,#0x100
  tst r1,#0x800
  bicne r1,r1,#0x2000
  orreq r1,r1,#0x2000
  str r1,[r5,#0x110]
  movw r2,#0xb624
  ldr r2,[r5,r2]
  cmp r2,#0
  beq done
  '''+mainaddress()+'''
  mov r0,r5
  '''+callgame(0xb0a00)+'''
  mov r7,r0
  movw r1,#0x20c
  cmp r7,r1
  beq clutch
  movw r1,#0x21c
  cmp r7,r1
  beq bomb1
  movw r1,#0x225
  cmp r7,r1
  bne done
  mov r0,#67
  b bomb
 bomb1:
  mov r0,#83
 bomb:
  movw r9,#1521
  movw r10,#323
  rsb r10,r10,#0
  b check
 clutch:
  mov r0,#73
  movw r9,#1520
  movw r10,#225
  bl mark
  cmp r0,#0
  bne emit
  mov r0,#161
  movw r9,#1522
 check:
  bl mark
  cmp r0,#0
  beq done
 emit:
  sub sp,sp,#160
  ldrh r0,[r6,#0x54]
  vmov s0,r0
  vcvt.f32.u32 s0,s0
  vldr s1,angle
  vmul.f32 s0,s0,s1
  vstr s0,[sp,#28]
  vmov s2,r10
  vcvt.f32.s32 s2,s2
  vstr s2,[sp,#32]
  '''+callgame(0x13efde8)+'''
  vldr s1,[sp,#32]
  vldr s2,[r6,#64]
  vmla.f32 s2,s0,s1
  vstr s2,[sp,#16]
  vldr s0,[sp,#28]
  '''+callgame(0x13efdf4)+'''
  vldr s1,[sp,#32]
  vldr s2,[r6,#72]
  vmla.f32 s2,s0,s1
  vstr s2,[sp,#24]
  vldr s0,[r6,#68]
  vstr s0,[sp,#20]
  movw ip,#0x70e0
  movt ip,#0x212
  ldr r0,[r8,ip]
  cmp r0,#0
  beq post
  mov r1,#0
  str r1,[sp,#36]
  str r1,[sp,#60]
  str r1,[sp,#76]
  ldr r2,[sp,#16]
  str r2,[sp,#48]
  str r2,[sp,#64]
  ldr r2,[sp,#24]
  str r2,[sp,#56]
  str r2,[sp,#72]
  vldr s1,above
  vadd.f32 s2,s0,s1
  vstr s2,[sp,#52]
  vldr s1,below
  vsub.f32 s2,s0,s1
  vstr s2,[sp,#68]
  add r1,sp,#36
  str r1,[sp]
  add r1,sp,#80
  str r1,[sp,#4]
  mov r1,#64
  str r1,[sp,#8]
  add r1,sp,#48
  add r2,sp,#64
  movw r3,#0x1054
  ldrb r3,[r5,r3]
  '''+callgame(0x183ad0)+'''
  ldrb r1,[sp,#36]
  cmp r1,#0
  beq post
  vstr s0,[sp,#20]
 post:
  mov r0,r5
  mov r1,r9
  add r2,sp,#16
  mov r3,#0
  bl #0x2c29c
  add sp,sp,#160
 done:
  mov r0,r4
  pop {r4,r5,r6,r7,r8,r9,r10,lr}
  b #0xb973c
 mark:
  vmov s0,r0
  vcvt.f32.u32 s0,s0
  mov r0,r5
  mov r1,#0
  mov r2,#0
  vmov s1,r1
  movw ip,#0x0a24
  movt ip,#0xb
  add ip,ip,r8
  bx ip
 got:
  .word 0x55545741
 angle:
  .word 0x38c90fdb
 above:
  .word 0x43960000
 below:
  .word 0x43fa0000
 ''')
def patched():
 d=bytearray((src/ns).read_bytes())
 assert d[160:192]==hashlib.sha256(d[256:0x184100]).digest()
 buildcode(d)
 d[160:192]=hashlib.sha256(d[256:0x184100]).digest()
 return bytes(d)
if __name__=='__main__':emit(ns,patched())
