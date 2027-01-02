from shots8 import *
# GUI list allocation reserved 0x250400..0x2504ff as alignment before
# LIST in journal.install. Use distinct offsets from the volcano context.
RAM=0x250440
ROWS=0x181d80
SHT=0x1763448
FID=0x15a0ce0
MGR=0x1892550
FAMS8=[(h,k)for h in HOSTS for k in FAMS[h]]
def load(r,a):return f'movw {r},#{a&65535}\nmovt {r},#{a>>16}\n'
def module8():
 assert sha256(v2).hexdigest()=='07bb3bb3188d75eb0a759452558fb56e2eff6c5163a5edb8080bbba1742eed5f'
 buf=bytearray(v2)
 def put(loc,code,old=None):
  start=loc+256
  text=asm(loc,code) if isinstance(code,str) else code
  src=asm(loc,old) if old else bytes(len(text))
  assert text and len(src)==len(text) and buf[start:start+len(src)]==src,(hex(loc),len(text))
  buf[start:start+len(text)]=text
 # Dynamic row binding. Read the game's existing shell table and file hashes,
 # never infer a family ID from the monster number. Store row+1 only (no game
 # resource pointers). r4 monster, r5 host, r6 main, r7 storage, r8 metadata.
 put(ROWS,b''.join(struct.pack('<4I',h,*crc(h,k),KIND[h,k])for h,k in FAMS8))
 put(0x181800,f"""
    push {{r4-r11,ip,lr}}
    {relative('r6',0x181804,0x1b1000)}
    ldr r6,[r6]
    {relative('r7',0x181814,RAM)}
    {relative('r8',0x181820,ROWS)}
    ldr r0,[r7,#20]
    cmp r0,#1
    beq scanned
    {load('r4',SHT)}
    add r4,r4,r6
    {load('r5',FID)}
    add r5,r5,r6
    {load('r9',DEF)}
    movw r10,#0x6d0
    movt r10,#1
    mov r11,#0
    mov ip,#0
 scan:
    ldr r0,[r4,#8]
    add r4,r4,#12
    add r11,r11,#1
    cmp r0,#0
    beq step
    cmp r0,r10
    bhi step
    add r0,r5,r0,lsl #3
    ldr r1,[r0,#4]
    cmp r1,r9
    bne step
    ldr r1,[r0]
    mov r2,#0
 inner:
    add r3,r8,r2,lsl #4
    ldr r3,[r3,#4]
    cmp r3,r1
    streq r11,[r7,r2,lsl #2]
    addeq ip,ip,#1
    beq step
    add r2,r2,#1
    cmp r2,#5
    blo inner
 step:
    cmp r11,#412
    blo scan
    cmp ip,#5
    moveq ip,#1
    movne ip,#2
    str ip,[r7,#20]
 scanned:
    pop {{r4-r11,ip,pc}}
 """)
 # Preload missing native families through GU's standard registration routine.
 # Only run for a live large monster on its own quest. Never evict GU's cache.
 put(0x7d3c,'bl 0x181700','bl 0x178a00')
 put(0x181700,f"""
    ldr r1,[r0]
    cmp r1,#0
    beq 0x178a00
    movw r2,#0xb5f0
    ldrh r2,[r1,r2]
    cmp r2,#45
    cmpne r2,#37
    bne 0x178a00
    push {{r4-r11,ip,lr}}
    mov r11,r0
    mov r4,r1
    mov r5,r2
    bl 0x181910
    cmp r0,#0
    beq done
    movw r0,#0x1428
    ldr r1,[r4,r0]
    cmp r1,#0
    ldrne r2,[r1,#0x370]
    cmpne r2,#0
    ble done
    bl 0x181980
 done:
    mov r0,r11
    pop {{r4-r11,ip,lr}}
    b 0x178a00
 """)
 put(0x181910,f"""
    push {{r4,lr}}
    bl 0x108c0
    cmp r5,#45
    movweq r1,#{STEEL}
    movwne r1,#{GREEN}
    cmp r0,r1
    movne r0,#0
    popne {{r4,pc}}
    bl 0x181800
    {relative('r6',0x181934,0x1b1000)}
    ldr r6,[r6]
    {relative('r7',0x181944,RAM)}
    {relative('r8',0x181950,ROWS)}
    ldr r0,[r7,#20]
    cmp r0,#1
    movne r0,#0
    pop {{r4,pc}}
 """)
 put(0x181980,f"""
    push {{r4-r11,ip,lr}}
    {load('r9',MGR)}
    ldr r9,[r6,r9]
    cmp r9,#0
    beq done
    mov r10,#0
 each:
    add r0,r8,r10,lsl #4
    ldr r0,[r0]
    cmp r0,r5
    bne next
    ldr r11,[r7,r10,lsl #2]
    subs r11,r11,#1
    cmp r11,#412
    bhs next
    add r0,r9,r11,lsl #2
    ldr r0,[r0,#0x1c]
    cmp r0,#0
    bne next
    ldr r0,[r7,#32]
    cmp r0,r4
    ldreq r0,[r7,#36]
    cmpeq r0,r9
    bne new
    ldr r0,[r7,#40]
    mov r1,#1
    tst r0,r1,lsl r10
    bne next
    b prereq
 new:
    str r4,[r7,#32]
    str r9,[r7,#36]
    mov r0,#0
    str r0,[r7,#40]
 prereq:
    add r0,r11,r11,lsl #1
    {load('r1',SHT+8)}
    add r1,r6,r1
    ldr r1,[r1,r0,lsl #2]
    mov r0,#0
    {load('ip',0x152960)}
    add ip,r6,ip
    blx ip
    cmp r0,#0
    beq next
    ldr r0,[r7,#40]
    mov r1,#1
    orr r0,r0,r1,lsl r10
    str r0,[r7,#40]
    mov r0,r9
    mov r1,r4
    mov r2,r11
    {load('ip',0x48c388)}
    add ip,r6,ip
    blx ip
 next:
    add r10,r10,#1
    cmp r10,#5
    blo each
 done:
    pop {{r4-r11,ip,pc}}
 """)
 # DE has already checked ownership against the ten enemy slots at 2c960.
 # Use DE's original mark/lookup/cleanup for all other monsters.
 put(0x2c960,'b 0x181b00','ldrh r0,[sb,r0]')
 put(0x181b00,f"""
    ldrh r0,[sb,r0]
    cmp r0,#37
    cmpne r0,#45
    bne 0x2c964
    push {{r4-r11,ip,lr}}
    mov r5,r0
    mov r4,r9
    mov r10,r8
    bl 0x181910
    cmp r0,#0
    beq finish
    {load('r9',MGR)}
    ldr r9,[r6,r9]
    cmp r9,#0
    beq finish
    ldr r11,[r10,#4]
    cmp r11,#412
    blo valid
    movw r1,#413
    cmp r11,r1
    cmnne r11,#1
    bne finish
    bl 0x181e00
    cmp r0,#412
    bhs finish
    mov r11,r0
 valid:
    add r0,r11,#1
    mov r1,#0
 look:
    add r3,r8,r1,lsl #4
    ldr r2,[r7,r1,lsl #2]
    cmp r2,r0
    beq found
    add r1,r1,#1
    cmp r1,#5
    blo look
    b finish
 found:
    ldr r0,[r3]
    cmp r0,r5
    bne finish
    ldr r0,[r10,#8]
    ldr r1,[r3,#12]
    cmp r0,r1
    bhs finish
    ldr r2,[r3,#8]
    {load('r0',0x2126a64)}
    ldr r0,[r6,r0]
    cmp r0,#0
    beq finish
    ldr r1,[r0]
    ldr r1,[r1,#0x38]
    {load('r3',DEF)}
    blx r1
    cmp r0,#0
    beq finish
    str r11,[r10,#4]
    add r1,r9,r11,lsl #2
    str r0,[r7,#28]
    str r1,[r7,#24]
 finish:
    mov r0,r5
    pop {{r4-r11,ip,lr}}
    b 0x2c964
 """)
 # Reject sentinel requests unless GU identifies exactly one compatible
 # setup class in this monster's families, with the requested kind in range.
 put(0x181e00,f"""
    push {{r4-r11,ip,lr}}
    mov r0,r10
    ldr r1,[r0]
    cmp r1,#0
    beq bad
    ldr ip,[r1,#20]
    cmp ip,#0
    beq bad
    blx ip
    cmp r0,#0
    beq bad
    mov r1,#0
    mvn r4,#0
    {load('r9',SHT+4)}
    add r9,r6,r9
 each:
    add r2,r8,r1,lsl #4
    ldr r3,[r2]
    cmp r3,r5
    bne next
    ldr r2,[r2,#12]
    ldr r3,[r10,#8]
    cmp r3,r2
    bhs next
    ldr r3,[r7,r1,lsl #2]
    sub r3,r3,#1
    cmp r3,#412
    bhs next
    add r2,r3,r3,lsl #1
    ldr r2,[r9,r2,lsl #2]
    cmp r0,r2
    bne next
    cmn r4,#1
    bne bad
    mov r4,r3
 next:
    add r1,r1,#1
    cmp r1,#5
    blo each
    mov r0,r4
    pop {{r4-r11,ip,pc}}
 bad:
    mvn r0,#0
    pop {{r4-r11,ip,pc}}
 """)
 # Read substitution, never edit the shared manager. Clear on entry, on
 # read and on every exit (including dead-owner/full-pool rejection).
 for site,old,dst in [(0x6d4c,0x2c8dc,0x181ca0),(0x6ddc,0x2cfc8,0x181cd0)]:
  put(site,f'bl {dst}',f'bl {old}')
  put(dst,relative('r2',dst,RAM+24)+f'mov r1,#0\nstr r1,[r2]\nstr r1,[r2,#4]\nb {old}')
 put(0x6dac,'b 0x181d00','ldr r7,[r1,#0x1c]')
 put(0x181d00,'''push {r2,r3}
    ldr r7,[r1,#0x1c]
 '''+relative('r2',0x181d08,RAM+24)+'''
    ldr r3,[r2]
    cmp r3,r1
    ldreq r7,[r2,#4]
    mov r3,#0
    str r3,[r2]
    str r3,[r2,#4]
    pop {r2,r3}
    cmp r3,r3
    b 0x6db0
 ''')
 for j in range(3):
  start,_,n=struct.unpack_from('<III',buf,16+16*j);off=0xa0+j*32
  if any(buf[off:off+32]):buf[off:off+32]=sha256(buf[start:start+n]).digest()
 return bytes(buf)
if __name__=='__main__':print(len(module8()))
