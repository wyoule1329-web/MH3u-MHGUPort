from common import *

RAM=0x250440
FAMILY=0x1763448
V00=0x17554e8
V01=0x17556a0
def volley():
 b=bytearray(plugin)
 def put(at,src,old=None):
  code=asm(at,src)
  offset=at+256
  prev=asm(at,old) if old else bytes(len(code))
  assert code and len(prev)==len(code) and b[offset:offset+len(code)]==prev,hex(at)
  b[offset:offset+len(code)]=code
  return at+len(code)
 # Extend only the private Lucent state. The old actor/record reset clears all
 # three stamps as well. The current action serial is stored plus one.
 put(0x1792cc,'b 0x179380','bx lr')
 put(0x179380,'''str r0,[r5,#20]
 str r0,[r5,#24]
 str r0,[r5,#28]
 bx lr''')
 # A private family-00 lookup merely means a request started. Count a real
 # shot only at the return hook if GU has a shell (r7). Do not count a
 # different owner's shell or family 01. Stock hooks still perform cleanup.
 put(0x181c58,'beq 0x179130','bxeq lr')
 put(0x179130,f'''
 {relative('r1',0x179130,CTX)}
 ldr r0,[r1]
 cmp r0,r4
 bxne lr
 movw r0,#0x73e8
 ldrh r0,[r4,r0]
 add r0,r0,#1
 str r0,[r1,#28]
 bx lr''')
 put(0x6ddc,'bl 0x179170','bl 0x181cd0')
 put(0x179170,f'''
 {relative('r2',0x179170,CTX)}
 ldr r1,[r2,#28]
 cmp r1,#0
 beq 0x181cd0
 cmp r7,#0
 strne r1,[r2,#20]
 mov r1,#0
 str r1,[r2,#28]
 b 0x181cd0''')
 # The observer runs after the native per-motion code and after the spin
 # hitbox check. r4=owner r5=Lucent state r7=record r8/r9=action r10=serial+1.
 put(0x179108,'b 0x178e40','pop {r4-r6,lr}')
 end=put(0x178e40,f'''
 cmp r8,#7
 bne done
 ldr r0,[r5,#20]
 cmp r0,r10
 beq done
 ldr r0,[r5,#24]
 cmp r0,r10
 beq done
 ldr r0,[r4,#0x500]
 cmp r9,#1
 bne tail
 {imm('r1',0x42920000)}
 cmp r0,r1
 blo done
 movt r1,#0x42b4
 cmp r0,r1
 bhs done
 mov r2,#3
 b post
 tail:
 ldr r1,[r5,#8]
 cmp r1,#0
 beq done
 cmp r9,#109
 cmpne r9,#110
 bne done
 {imm('r1',0x42bc0000)}
 cmp r0,r1
 blo done
 movt r1,#0x42ee
 cmp r0,r1
 bhs done
 mov r2,#0
 post:
 str r10,[r5,#24]
 bl 0x180b60
 done:
 pop {{r4-r6,lr}}
 b 0x17910c
 ''')
 assert end<=0x179000
 # Use the same row that was resolved by the existing native preload. Query
 # the setup ABI of this row before allocating anything. The two supported
 # parameter layouts are the GU Base00 and Base01 call forms used by DE.
 end=put(0x180b60,f'''
 {relative('r3',0x180b60,0x1b1000)}
 {relative('ip',0x180b6c,RAM)}
 push {{r4-r11,ip,lr}}
 sub sp,sp,#80
 mov r8,r2
 ldr r6,[r3]
 ldr r9,[ip,#12]
 subs r9,r9,#1
 cmp r9,#412
 bhs quit
 {imm('r3',0x1892550)}
 ldr r10,[r6,r3]
 cmp r10,#0
 beq quit
 add r1,r9,r9,lsl #1
 {imm('r0',FAMILY+4)}
 add r0,r6,r0
 ldr r11,[r0,r1,lsl #2]
 cmp r11,#0
 beq quit
 mov r1,#0
 mov r2,#0
 clear:
 str r1,[sp,r2]
 add r2,r2,#4
 cmp r2,#80
 blo clear
 str r9,[sp,#4]
 str r4,[sp,#12]
 {imm('r5',V00)}
 add r5,r6,r5
 str r5,[sp]
 ldr ip,[r5,#20]
 cmp ip,#0
 beq quit
 mov r0,sp
 blx ip
 cmp r0,r11
 moveq r11,#48
 beq launch
 {imm('r5',V01)}
 add r5,r6,r5
 str r5,[sp]
 ldr ip,[r5,#20]
 cmp ip,#0
 beq quit
 mov r0,sp
 blx ip
 cmp r0,r11
 bne quit
 mov r11,#64
 mov r0,r4
 mov r1,#143
 add r2,sp,#64
 {imm('ip',0xc1708)}
 add ip,r6,ip
 blx ip
 launch:
 mov r0,r11
 mov r1,#16
 {imm('ip',0x3f94a8)}
 cmp r11,#48
 movwne ip,#0xaf28
 movtne ip,#0x3f
 add ip,r6,ip
 blx ip
 cmp r0,#0
 beq quit
 mov r1,r0
 str r5,[r1]
 str r9,[r1,#4]
 str r8,[r1,#8]
 str r4,[r1,#12]
 mov r2,#0
 str r2,[r1,#28]
 mvn r3,#0
 lsl r3,r3,#16
 cmp r11,#48
 bne large
 {imm('ip',0x191e850)}
 add ip,r6,ip
 ldm ip,{{r0,r2,ip}}
 str r0,[r1,#16]
 str r2,[r1,#20]
 str ip,[r1,#24]
 {imm('ip',0x1627640)}
 add ip,r6,ip
 ldm ip,{{r0,r2,ip}}
 str r0,[r1,#32]
 str r2,[r1,#36]
 str ip,[r1,#40]
 str r3,[r1,#44]
 b submit
 large:
 ldr ip,[sp,#64]
 str ip,[r1,#16]
 ldr ip,[sp,#68]
 str ip,[r1,#20]
 ldr ip,[sp,#72]
 str ip,[r1,#24]
 str r2,[r1,#32]
 str r2,[r1,#36]
 str r2,[r1,#40]
 str r2,[r1,#44]
 ldr ip,[r7,#0x50]
 str ip,[r1,#48]
 ldr ip,[r7,#0x54]
 str ip,[r1,#52]
 ldr ip,[r7,#0x58]
 str ip,[r1,#56]
 movw ip,#0xffff
 str ip,[r1,#60]
 submit:
 mov r0,r10
 mov r2,#0
 mov r3,#0
 {imm('ip',0x48c4f0)}
 add ip,r6,ip
 blx ip
 add r8,r8,#1
 cmp r8,#3
 beq quit
 cmp r8,#8
 blo launch
 quit:
 add sp,sp,#80
 pop {{r4-r11,ip,pc}}
 ''')
 assert end<0x181000
 for j in range(3):
  off,va,n=struct.unpack_from('<III',b,16+j*16)
  h=0xa0+32*j
  if any(b[h:h+32]):
   assert plugin[h:h+32]==hashlib.sha256(plugin[off:off+n]).digest()
   b[h:h+32]=hashlib.sha256(b[off:off+n]).digest()
 return bytes(b)
if __name__=='__main__':print(len(volley()))
