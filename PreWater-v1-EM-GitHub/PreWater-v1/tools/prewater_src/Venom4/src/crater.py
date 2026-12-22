"""Extend the supplied V4 Definitive module. No replacement of native stage files."""
from volcanic import *
from runtime import asm,relative
from hashlib import sha256
import zlib
TOUR=11197
FIRST=min(QIDS)
DESC=0x24e000
TIMERS=0x24fa00
ART=0x24fc00
FIELDS=range(40,45)
ANCHOR={12:11201,13:11301,14:11405}
def controls(read,m):
    target,actor=IDENT[m]
    ids=[-((actor<<8)+k) for k in FIELDS]
    if m in OWNERS:
        blob=read('mhgu_de/'+OWNERS[m]+'.bin')
        pos=struct.unpack_from('<I',blob,blob.index(b'FILE')+4)[0]+8
        ids.extend(struct.unpack_from('<5I',blob,pos+40*4))
    elif actor>255:
        ids.extend([-(((actor&255)<<8)+k) for k in FIELDS])
    else:ids+=ids
    out=[]
    for fid,kind in zip(ids,list(TYPES)*2):
        path=routepath(m,kind).replace('/',chr(92)).encode()
        out.append(struct.pack('<iIIhH',fid,zlib.crc32(path)^0xffffffff,TYPES[kind],-1,0))
    return b''.join(out)

def patch(raw,read):
    assert list(QIDS)==list(range(11263,11276))
    b=bytearray(raw)
    assert struct.unpack_from('<I',b,60)[0]==0x137c0
    assert sum(struct.unpack_from('<3I',b,52))==DESC
    # Separate clocks and per-hunt selectors. Keep all prior addresses stable.
    struct.pack_into('<I',b,60,0x157c0)
    def put(at,src,old=None):
        d=src if isinstance(src,bytes) else asm(at,src)
        prev=bytes(len(d)) if old is None else asm(at,old)
        assert len(d)==len(prev) and b[256+at:256+at+len(d)]==prev,(hex(at),len(d),len(prev))
        b[256+at:256+at+len(d)]=d
    def hook(at,old,dest,src):
        put(at,f'b {dest}',old);put(dest,src)
    def test(reg,tmp):
        return f'movw {tmp},#{FIRST}\nsub {tmp},{reg},{tmp}\ncmp {tmp},#12\n'
    def normalize(reg,tmp):
        return test(reg,tmp)+f'movwls {reg},#{TOUR}\n'
    def lit(reg,at,dest):return relative(reg,at,dest)
    def short(lst):return '.short '+','.join(map(str,lst))
    put(0x17a004,'mov r3,#30','mov r3,#17')
    put(0x17a03c+34,struct.pack('<13H',*QIDS))
    hook(0x17c200,'ldr r1,[r0,#8]',0x17ca00,
         'ldr r1,[r0,#8]\n'+test('r1','r2')+"""
        bhi 0x17c204
        adr r3,anchors
        add r2,r2,r2
        ldrh r1,[r3,r2]
        b 0x17a130
    anchors:
    """+short(ANCHOR[H[m][-1]] for m in QIDS.values()))
    # DE owner substitution applies only to the three ported subspecies.
    hook(0x17a900,'movw r2,#11278',0x17ca80,test('r0','r2')+"""
        movwhi r2,#11278
        bhi 0x17a904
        adr r3,owners
        add r2,r2,r2
        ldrh r0,[r3,r2]
        b 0x17a91c
    owners:
    """+short(H[m][0] if m in OWNERS else q for q,m in QIDS.items()))
    hook(0x17ab10,'sub r1,r1,#78',0x17cb00,"""
        sub r2,r1,#63
        cmp r2,#12
        subhi r1,r1,#78
        bhi 0x17ab14
        mov r1,r2
        adr r2,ranks
        b 0x17ab20
    ranks:
        .byte """+','.join(str(112-H[m][-1]) for m in QIDS.values()))
    # Only normalize the ID at the V4 map/UI/particle comparisons. The
    # quest manager, objective and save records keep each real hunt ID.
    hook(0x17c240,'movw r2,#11197',0x17cb80,normalize('r0','r2')+'movw r2,#11197\nb 0x17c244')
    hook(0x17c280,'ldr r7,[r1,#8]',0x17cbc0,'ldr r7,[r1,#8]\n'+normalize('r7','r3')+'b 0x17c284')
    put(0x17cc00,'push {r4,lr}\nbl 0x108c0\n'+normalize('r0','r1')+'pop {r4,pc}')
    for at in (0x17a438,0x17a804,0x17c634,0x17c878,0x17c91c):
        put(at,'bl 0x17cc00','bl 0x108c0')
    hook(0x17c500,'movw r2,#11197',0x17cc40,test('r4','r2')+"""
        bls 0x17c50c
        movw r2,#11197
        b 0x17c504
    """)
    hook(0x17c000,'movw r2,#11278',0x17cc80,test('r5','r2')+"""
        bls 0x17c010
        movw r2,#11278
        b 0x17c004
    """)
    hook(0x17c57c,'mov r0,r1',0x17cd00,'mov r0,r1\n'+test('r4','r2')+"""
        bhi 0x17c580
        push {r4-r10,lr}
    """+lit('r5',0x17cd18,DESC)+lit('r6',0x17cd24,0x17e000)+lit('r7',0x17cd30,0x1b1000)+"""
        add r5,r5,r2,lsl #9
        add r6,r6,r2,lsl #8
        ldr r7,[r7]
        ldr r3,[r5]
        cmp r3,#0
        bne ready
        mov r3,#252
    copy:
        ldr ip,[r0,r3]
        str ip,[r5,r3]
        subs r3,r3,#4
        bne copy
        add r4,r5,#256
        str r4,[r5,#160]
        mov r8,#10
        str r8,[r5,#156]
    selector:
        ldr r1,[r6],#4
        cmp r1,#0
        bpl matched
        rsb r1,r1,#0
        movw r9,#0x7ea4
        movt r9,#0x159
        add r9,r9,r7
        mov r10,#137
    search:
        ldr r3,[r9],#8
        cmp r3,r1,lsr #8
        beq found
        subs r10,r10,#1
        bne search
        mvn r1,#0
        b matched
    found:
        ldr r9,[r9,#-4]
        movw r3,#0x2a68
        movt r3,#0x173
        add r3,r7,r3
        ldr r3,[r3,r9,lsl #2]
        and r1,r1,#255
        ldr r1,[r3,r1,lsl #2]
    matched:
        str r1,[r4],#4
        ldmia r6!,{r1,r2,r3}
        stmia r4!,{r1,r2,r3}
        subs r8,r8,#1
        bne selector
        ldr r2,[r0]
        dmb ish
        str r2,[r5]
    ready:
        dmb ish
        mov r0,r5
        pop {r4-r10,lr}
        b 0x17c580
    """)
    # Use the already tested V8 transition-end code. Supply separate
    # matching entries and clock addresses for the Coastal Volcano hunts.
    hook(0x17b220,'movw r1,#11278',0x17ce40,test('r0','r1')+"""
        movwhi r1,#11278
        bhi 0x17b224
        mov r0,r1
    """+lit('r1',0x17ce58,0x17f000)+lit('r2',0x17ce64,TIMERS)+"""
        add r1,r1,r0,lsl #5
        add r0,r2,r0,lsl #5
        b 0x17b234
    """)
    for i,m in enumerate(QIDS.values()):
        put(0x17e000+256*i,controls(read,m))
        adj=links(m)
        put(0x17f000+32*i,struct.pack('<16H',*IDENT[m],*[mask(adj.get(a,())) for a in range(14)]))
    # The detail panel looks up the picture separately from the label.
    # At DE's existing board callback switch the picture table pointer
    # only if it still refers to GU's table or our own display copy.
    # Copy Volcano's two GUI IDs to the Dunes slot in the private copy.
    # Never change a quest record, the stage ID or the original table.
    hook(0x1589f8,'ldr r5,[r0]',0x17d000,"""
        push {r0-r4,r6-r8}
    """+lit('r2',0x17d004,0x1b1000)+lit('r3',0x17d010,ART)+"""
        ldr r2,[r2]
        movw r4,#0xff74
        movt r4,#0x183
        add r4,r4,r2
        movw r6,#0x4c00
        movt r6,#0x163
        add r6,r6,r2
        ldr r7,[r4]
        cmp r7,r6
        cmpne r7,r3
        bne finish
        ldr r1,[r0,#16]
        cmp r1,#0
        beq restore
        ldrb r2,[r1,#16]
        cmp r2,#5
        bne restore
        ldr r1,[r1,#8]
        movw r2,#11197
        cmp r1,r2
        beq use
    """+test('r1','r2')+"""
        bhi restore
    use:
        cmp r7,r3
        beq select
        mov r8,#0
    copy:
        ldr r2,[r6,r8]
        str r2,[r3,r8]
        add r8,r8,#4
        cmp r8,#384
        blo copy
        ldr r1,[r6,#96]
        ldr r2,[r6,#100]
        str r1,[r3,#60]
        str r2,[r3,#64]
        dmb ish
        str r3,[r4]
    select:
        ldr r8,[r0]
        add r1,r6,#60
        cmp r8,r1
        addeq r1,r3,#60
        streq r1,[r0]
        b finish
    restore:
        cmp r7,r3
        bne finish
        str r6,[r4]
        ldr r8,[r0]
        sub r8,r8,r3
        cmp r8,#384
        addlo r1,r6,r8
        strlo r1,[r0]
    finish:
        pop {r0-r4,r6-r8}
        ldr r5,[r0]
        b 0x1589fc
    """)
    for j in range(3):
        start,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
    assert len(raw)==len(b)
    return bytes(b)
