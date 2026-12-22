"""Separate the port's Hunter's Notes aliases in the existing DE character store.

Never reclassify a historical host record. Keep the original GU result pipeline,
the validated MH4S opener/sealer and the DE scale conversion code. Each new
record is keyed by the corresponding Notes ID, not the host or borrowed slot.
"""
from live import *
# (quest, GU host ID, Notes ID). Tally paths for the two Wroggi quests use
# Ioprey's actor, and the Great Baggi owner may use any of the leased slots.
TARGETS=[(11369,37,0xd25),(11294,37,0xc25),(11293,45,0xc2d),
 (11277,47,0xd2f),(11251,55,0xc37),(11252,42,0xc2a),
 (11276,597,0xd55),(11276,85,0xd55),(11276,0x1022,0x1d22),(11197,0x1022,0x1d22)]
KEYS=sorted({alias for q,host,alias in TARGETS})
# The order is part of the dispatcher ABI.
SITES=[(0x95c,0x17ff00),(0x9a4,0x17ff80),(0x9ec,0x180000),(0xa34,0x17fe00),
 (0xac4,0x1dfe4),(0xb0c,0x1e1f0),(0xb54,0x1e1f8),(0xb9c,0x1e47c)]
ENTRY=0x17d740
DISPATCH=0x17d800
KEY_TABLE=0x17dc80
SEAL=0x17dd00
PWL_FIX=0x17de00
def build():
 b=bytearray(runtime)
 def put(at,src,old=None):
  payload=asm(at,src) if isinstance(src,str)else src
  was=asm(at,old)if old else bytes(len(payload))
  assert b[256+at:256+at+len(payload)]==was and len(payload)==len(was),hex(at)
  b[256+at:256+at+len(payload)]=payload
  return at+len(payload)
 # Every trampoline retains the prior delegate for non-matching IDs. The
 # size-to-centimetre hook (0xa7c) intentionally keeps host conversion.
 for i,(site,delegate) in enumerate(SITES):
  loc=ENTRY+20*i
  put(site,f'bl {loc}',f'bl {delegate}')
  assert put(loc,relative('r2',loc,delegate)+f'mov r1,#{i}\nb {DISPATCH}')==loc+20
 assert put(KEY_TABLE,b''.join(struct.pack('<HHH',*r)for r in TARGETS)+bytes(6))<SEAL
 # Assembly counterpart of the native DE store_seal call. Reuse the
 # installed compiler's exact store block lookup, calculation and epilogue.
 assert runtime[256+0x1cf00:256+0x1cf04]==asm(0x1cf00,'movw r1,#0x7f78')
 assert runtime[256+0x1cff0:256+0x1cff4]==asm(0x1cff0,'pop {r4,r5,r6,r10,fp,pc}')
 put(SEAL,'push {r4,r5,r6,r10,fp,lr}\nb 0x1cf00')
 # Fallback must leave all saved GU arguments untouched.
 # r1 is the operation on entry, so materialize the caller bound after saving it.
 start=relative('r3',DISPATCH,KEY_TABLE)+relative('ip',DISPATCH+12,0x1b1cb0)+'''
    push {r4-r10,lr}
    mov r5,r1
 '''+relative('r1',DISPATCH+32,0x38d990-journal.SHIFT)
 end=put(DISPATCH,start+f'''
    mov r4,r0
    mov r8,r2
    mov r9,r3
    ldrh r6,[r4,#4]
    ldr r7,[r4,#8]
    cmp r5,#4
    bhs quest
    mov r10,r9
 read_next:
    ldrh r0,[r10,#4]
    cmp r0,#0
    beq maybe_result
    cmp r6,r0
    beq read
    add r10,r10,#6
    b read_next
 maybe_result:
    cmp r5,#3
    bne fallback
    ldr r0,[r4,#28]
    sub r0,r0,r1
    cmp r0,#0x34c
    bhs fallback
 quest:
    movw r2,#0x1064
    sub r2,r6,r2
    cmp r2,#6
    bhi get_quest
    ldrsb r2,[ip,r2]
    cmp r2,#40
    bne fallback
    movw r6,#597
 get_quest:
    bl 0x108c0
    cmp r0,#0
    beq fallback
 find:
    ldrh r1,[r9]
    cmp r1,#0
    beq fallback
    cmp r1,r0
    bne next
    ldrh r1,[r9,#2]
    cmp r6,r1
    ldrhne r1,[r9,#4]
    cmpne r6,r1
    beq found
 next:
    add r9,r9,#6
    b find
 found:
    ldrh r6,[r9,#4]
    cmp r5,#3
    beq read
    cmp r5,#6
    blo count_write
    mov r0,#0
    str r0,[r4]
    uxth r7,r7
    cmp r7,#0
    beq handled
    mov r0,r6
    bl 0x1d004
    cmp r0,#0
    beq handled
    cmp r5,#6
    beq largest
    ldrh r1,[r0,#6]
    cmp r1,#0
    beq save_min
    cmp r7,r1
    bhs handled
 save_min:
    strh r7,[r0,#6]
    b changed
 largest:
    ldrh r1,[r0,#8]
    cmp r7,r1
    bls handled
    strh r7,[r0,#8]
 changed:
    mov r0,#1
    str r0,[r4]
    bl {SEAL}
    b handled
 count_write:
    cmp r7,#0
    beq handled
    mov r0,r6
    bl 0x1d004
    cmp r0,#0
    beq handled
    cmp r5,#4
    addeq r0,r0,#2
    addne r0,r0,#4
    ldrh r1,[r0]
    add r1,r1,r7
    uxth r1,r1
    movw r2,#9999
    cmp r1,r2
    movhi r1,r2
    strh r1,[r0]
    bl {SEAL}
    b handled
 read:
    sub sp,sp,#8
    mov r0,sp
    bl 0x1cb74
    ldr r1,[sp]
    add sp,sp,#8
    cmp r0,#2
    bne zero
    ldrh r2,[r1,#6]
    add r1,r1,#16
 record_loop:
    cmp r2,#0
    beq zero
    ldrh r3,[r1]
    cmp r3,r6
    beq read_field
    sub r2,r2,#1
    add r1,r1,#12
    b record_loop
 read_field:
    cmp r5,#3
    bne counts
    cmp r7,#0
    ldrheq r0,[r1,#6]
    ldrhne r0,[r1,#8]
    b answer
 counts:
    cmp r5,#1
    ldrheq r0,[r1,#2]
    beq answer
    cmp r5,#2
    ldrheq r0,[r1,#4]
    beq answer
    ldrh r0,[r1,#2]
    ldrh r2,[r1,#4]
    add r0,r0,r2
    movw r2,#9999
    cmp r0,r2
    movhi r0,r2
    b answer
 zero:
    mov r0,#0
 answer:
    str r0,[r4]
 handled:
    mov r0,#1
    pop {{r4-r10,pc}}
 fallback:
    mov r0,r4
    mov ip,r8
    pop {{r4-r10,lr}}
    bx ip
 ''')
 assert end<=KEY_TABLE
 # Native PWLF has already matched the resource suffix, old motion and
 # model index. Copy GU's remaining profile fields only for these two new
 # records, on the original change from motion zero.
 put(0x14fc68,f'b {PWL_FIX}','str lr,[r0,r1]')
 assert put(PWL_FIX,'''
    str lr,[r0,r1]
    cmp ip,#0
    bne skip
    push {r4,r7}
    ldr r4,[sp,#0x1c]
    cmp r2,#93
    cmpeq lr,#9
    cmpeq r4,#158
    addeq r4,r0,r1
    moveq r7,#4
    streq r7,[r4,#8]
    beq finish
    cmp r2,#168
    cmpeq lr,#17
    cmpeq r4,#174
    addeq r4,r0,r1
    movweq r7,#3
    movteq r7,#2
    streq r7,[r4,#12]
 finish:
    pop {r4,r7}
 skip:
    b 0x14fc6c
 ''')<0x17dff0
 for i in range(3):
  o,_,n=struct.unpack_from('<III',b,16+16*i);h=0xa0+i*32
  if any(b[h:h+32]):b[h:h+32]=hashlib.sha256(b[o:o+n]).digest()
 return bytes(b)
if __name__=='__main__':
 d7.raw=build()
 print('size',len(d7.raw))
 dis(DISPATCH,60)
