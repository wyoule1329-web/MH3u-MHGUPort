from core import *
SANDIDS=custom[:16]+[11251,11252]
route=[(-3520,-1200),(-3460,-2100),(-3270,-680),(-3160,420),(-3210,1680),(-3500,90)]
nodes=[(x,hr.floor(7,(x,0,z)),z,410)for x,z in route]
def spawns():
 files={}
 assert hr.DISPLAY[7]==9 and len(SANDIDS)==18
 for q in SANDIDS:
  rows=qq(q)
  i,=[k for k,(n,t,b) in enumerate(rows)if 'emSetList/z_m05d_' in n]
  n,t,b=rows[i];new=bytearray(b)
  k=f.u(b,8+4*6)
  assert f.h(b,k+8)==3
  for j,(x,z,yaw) in enumerate([(-3610,240,32768),(-3190,575,32768),(-3450,-355,32768)]):
   p=k+10+36*j
   assert f.h(b,p)==0x1031 and b[p+4:p+8]==bytes((255,7,1,0))
   new[p+4]=7
   y=hr.floor(7,(x,0,z));assert abs(y+3)<0.02
   struct.pack_into('<3f',new,p+12,x,y,z);struct.pack_into('<H',new,p+28,yaw)
  rows[i]=n,t,bytes(new)
  files[NX+f'loc/arc/quest/q{q:07}.arc']=pack(rows)
 return files
def water(put):
 # Only apply to non-ship Delex, private pack kind 3, group 7 and internal area 7.
 put(0xf15e8,'b 0x182b80','cmp r1,#255')
 put(0x182b80,'''ldrh r2,[r0]
    movw r3,#0x703
    cmp r2,r3
    ldrbeq r2,[r0,#0x18]
    cmpeq r2,#7
    beq 0x182ba0
    cmp r1,#255
    b 0xf15ec''')
 put(0x182ba0,relative('r2',0x182ba0,0x182c00)+'''cmp r1,#6
    movhs r1,#0
    add r2,r2,r1,lsl #4
    strb r1,[r0,#0x48]
    ldr r3,[r2]
    str r3,[r0,#0x30]
    ldr r3,[r2,#4]
    str r3,[r0,#0x34]
    ldr r3,[r2,#8]
    str r3,[r0,#0x38]
    mov r3,#0
    str r3,[r0,#0x3c]
    ldr r3,[r2,#12]
    str r3,[r0,#0x40]
    bx lr''')
 put(0x182c00,b''.join(struct.pack('<4f',*node)for node in nodes))
 # Delex slot 119, immediately after the pack tick. Preserve all of the original FX update.
 put(0xf667c,'bl 0x182c80','mov r0,r4')
 put(0x182c80,'''mov r0,r4
   cmp r9,#0
   bxne lr
   movw r1,#0x1054
   ldrb r2,[r4,r1]
   cmp r2,#7
   bxne lr
   movw r1,#0x5ce4
   ldrb r2,[r7,r1]
   cmp r2,#7
   bxne lr
   movw r1,#0x7420
   ldrb r2,[r4,r1]
   cmp r2,#1
   bxne lr
   b 0x182cc0''')
 # The end of the existing 0x1000-byte notes index buffer (165 x 4 bytes used).
 # No additional save fields or actor layout changes.
 put(0x182cc0,'push {r4-r10,lr}\n'+relative('r5',0x182cc4,0x251c00)+'''mov r6,#16
  find:
   ldr r1,[r5]
   cmp r1,r4
   cmpne r1,#0
   beq found
   add r5,r5,#32
   subs r6,r6,#1
   bne find
   mov r5,#0
   b 0x182e40
  found:
   movw r8,#0x73e0
   ldrh r8,[r4,r8]
   uxtb r2,r8
   cmp r2,#3
   cmpne r2,#6
   bne clear
   ldrb r2,[r7,#0x1a1]
   orr r8,r8,r2,lsl #16
   cmp r1,r4
   ldreq r2,[r5,#4]
   cmpeq r2,r8
   bne start
   vldr s0,[r7,#64]
   vldr s1,[r5,#8]
   vsub.f32 s0,s0,s1
   vmul.f32 s0,s0,s0
   vldr s1,[r7,#68]
   vldr s2,[r5,#12]
   vsub.f32 s1,s1,s2
   vmla.f32 s0,s1,s1
   vldr s1,[r7,#72]
   vldr s2,[r5,#16]
   vsub.f32 s1,s1,s2
   vmla.f32 s0,s1,s1
   vmov.f32 s1,#4.0
   vcmp.f32 s0,s1
   vmrs apsr_nzcv,fpscr
   bhi start
   ldr r2,[r5,#20]
   add r2,r2,#1
   str r2,[r5,#20]
   cmp r2,#150
   blo finish
   b 0x182e80
  start:
   str r4,[r5]
   str r8,[r5,#4]
   add r1,r7,#64
   ldm r1,{r2,r3,r6}
   add r1,r5,#8
   stm r1,{r2,r3,r6}
   mov r2,#0
   str r2,[r5,#20]
   b finish
  clear:
   mov r2,#0
   str r2,[r5]
  finish:
   mov r0,r4
   pop {r4-r10,pc}''')
 put(0x182e40,relative('r5',0x182e40,0x251c00)+'''lsr r2,r4,#5
   and r2,r2,#15
   add r5,r5,r2,lsl #5
   mov r1,#0
   b 0x182cf8''')
 # Return a stalled swim or jump to standard AI through Delex's ordinary end-of-dive slot.
 put(0x182e80,relative('r6',0x182e80,0x1b1000)+'''ldr r6,[r6]
   mov r1,#0
   str r1,[r5]
   str r1,[r7,#0x50]
   mov r0,r4
   movw ip,#0xf6e8
   movt ip,#0xb
   add ip,ip,r6
   blx ip
   mov r0,r4
   movw ip,#0xf7bc
   movt ip,#0xb
   add ip,ip,r6
   blx ip
   mov r0,r4
   ldr r1,[r4]
   ldr ip,[r1,#1000]
   blx ip
   mov r0,r4
   pop {r4-r10,pc}''')
if __name__=='__main__':
 b=build(water);d7.raw=b;dis(0x182ce0,32)
 print(nodes,len(spawns()))
