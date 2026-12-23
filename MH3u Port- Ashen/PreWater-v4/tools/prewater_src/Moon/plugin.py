"""Position-independent extension for the Passage build's existing Lucent handlers."""
from monster import *
from runtime import asm,relative
CTX=0x24d380 # actor, record, ticks left, sharpen serial+1, spin acknowledgement
def imm(reg,v,cond=''):
 return f'movw{cond} {reg},#{v&65535}\nmovt{cond} {reg},#{v>>16}\n'
def plugin():
 b=bytearray(core)
 def put(at,src,old=None):
  code=asm(at,src)
  offset=at+256
  prev=asm(at,old) if old else bytes(len(code))
  assert code and len(prev)==len(code) and b[offset:offset+len(code)]==prev,hex(at)
  b[offset:offset+len(code)]=code
  return at+len(code)

 # Preload the same two native families as Green. Select the private file
 # only for the Lucent quest and only when the original family hash matches.
 put(0x181f10,'beq 0x181f28','movweq r1,#11294')
 put(0x181f28,'movw r1,#11369\ncmp r0,r1\nmovwne r1,#11294\nbx lr')
 put(0x181bb8,'bl 0x181c20','ldr r2,[r3,#8]')
 checks=''
 for k in (0,1):
  v=hashpath(family(k,12))
  assert struct.unpack_from('<I',core,256+0x181d80+(3+k)*16+8)[0]==v
  checks+=imm('r1',v)+'cmp r2,r1\n'+imm('r2',hashpath(family(k)),'eq')+'bxeq lr\n'
 assert put(0x181c20,f"""
  ldr r2,[r3,#8]
  cmp r5,#37
  bxne lr
  push {{r2,lr}}
  bl 0x108c0
  pop {{r2,lr}}
  movw r1,#11369
  cmp r0,r1
  bxne lr
  {checks}
  bx lr
 """)<=0x181ca0

 # Add an observer ahead of DE's attackEx handler. The normal handler
 # retains its arguments and control over the original function.
 put(0x3d04,'bl 0x178a40','bl 0x92cb8')
 lo=sum(1<<i for i in TAIL);hi=sum(1<<i for i,n in enumerate(ADDED) if n in TAIL)
 assert put(0x178a40,f"""
  {relative('r3',0x178a40,CTX)}
  push {{r4-r8,lr}}
  mov r5,r3
  mov r6,r0
  ldr r4,[r6]
  cmp r4,#0
  beq done
  movw r0,#0xb5f0
  ldrh r0,[r4,r0]
  cmp r0,#37
  bne done
  bl 0x108c0
  movw r1,#11369
  cmp r0,r1
  bne done
  movw r0,#0x1428
  ldr r7,[r4,r0]
  cmp r7,#0
  beq done
  ldr r0,[r7,#0x370]
  cmp r0,#0
  ble done
  bl 0x1792a0
  ldr r1,[r6,#8]
  cmp r1,#42
  bhs done
  ldr r0,[r6,#4]
  cmp r0,#0
  bne status
  cmp r1,#17
  cmpne r1,#30
  cmpne r1,#38
  bne status
  movw r0,#0x73e0
  add r0,r4,r0
  ldrh r2,[r0]
  movw ip,#0x6d07
  cmp r2,ip
  add ip,ip,#256
  cmpne r2,ip
  bne status
  ldrh r2,[r0,#8]
  add r2,r2,#1
  str r2,[r5,#16]
 status:
  ldr r0,[r5,#8]
  cmp r0,#0
  beq done
  {imm('r2',lo)}
  cmp r1,#32
  movwhs r2,#{hi}
  movths r2,#0
  and r3,r1,#31
  mov r0,#1
  tst r2,r0,lsl r3
  addne r1,r1,#42
  strne r1,[r6,#8]
 done:
  mov r0,r6
  pop {{r4-r8,lr}}
  b 0x92cb8
 """)<=0x178c00

 # Start a new context on either actor or work record change.
 put(0x1792a0,"""
  ldr r0,[r5]
  cmp r0,r4
  ldreq r0,[r5,#4]
  cmpeq r0,r7
  bxeq lr
  str r4,[r5]
  str r7,[r5,#4]
  mov r0,#0
  str r0,[r5,#8]
  str r0,[r5,#12]
  str r0,[r5,#16]
  bx lr
 """)
 # End the context on quest mismatch, despawn or death. Avoid the
 # cloak's separate pose-based reset during knockdown or recovery.
 for at,cc in [(0x178c4c,'ne'),(0x178c54,'eq'),(0x178c60,'le')]:
  put(at,f'b{cc} 0x179300',f'b{cc} 0x178d48')
 put(0x179300,"""
  ldr r0,[r6,#0x38]
  cmp r0,r4
  moveq r0,#0
  streq r0,[r6,#0x38]
  streq r0,[r6,#0x40]
  b 0x178d48
 """)
 # Use the pre-AI frame callback to expire the charge once per logic
 # tick, independently of draw and cloak callbacks. r3 is the cloak ctx.
 put(0x178a20,'b 0x179340','b 0x2deb0')
 put(0x179340,"""
  ldr r2,[r3,#0x38]
  cmp r2,r1
  bne 0x2deb0
  ldr r2,[r3,#0x40]
  cmp r2,#0
  subne r2,r2,#1
  strne r2,[r3,#0x40]
  b 0x2deb0
 """)
 # The existing per-motion hook has verified quest, actor and living state.
 # Compare positive float frame bits, reject NaN/negative/out-of-range.
 put(0x178cb8,'bl 0x179050','cmp r8,#1')
 assert put(0x179050,f"""
  push {{r4-r6,lr}}
  add r5,r6,#0x38
  bl 0x1792a0
  ldr r0,[r4,#0x500]
  cmp r8,#1
  bne spin
  cmp r9,#35
  bne done
  {imm('r1',0x43140000)}
  cmp r0,r1
  blo done
  movt r1,#0x433d
  cmp r0,r1
  bhs done
  ldr r0,[r5,#12]
  cmp r0,r10
  beq done
  str r10,[r5,#12]
  movw r0,#2700
  str r0,[r5,#8]
  b done
 spin:
  cmp r8,#7
  bne done
  cmp r9,#109
  cmpne r9,#110
  bne done
  {imm('r1',0x42b00000)}
  cmp r0,r1
  blo done
  movt r1,#0x42f4
  cmp r0,r1
  bhs done
  ldr r1,[r5,#16]
  cmp r1,r10
  beq done
  str r10,[r5,#16]
  ldr r2,[r5,#8]
  cmp r2,#0
  moveq r2,#84
  movne r2,#85
  mov r0,r4
  mov r1,#0
  mov r3,#0
  bl 0x179650
 done:
  pop {{r4-r6,lr}}
  cmp r8,#1
  bx lr
 """)<=0x179200
 put(0x179650,f"""
  {relative('ip',0x179650,0x1b1000)}
  ldr ip,[ip]
  add ip,ip,#0x70000
  add ip,ip,#0xdc00
  add ip,ip,#44
  bx ip
 """)
 for j in range(3):
  off,va,n=struct.unpack_from('<III',b,16+j*16)
  h=0xa0+32*j
  if any(b[h:h+32]):
   assert core[h:h+32]==hashlib.sha256(core[off:off+n]).digest()
   b[h:h+32]=hashlib.sha256(b[off:off+n]).digest()
 return bytes(b)
if __name__=='__main__':print(len(plugin()))
