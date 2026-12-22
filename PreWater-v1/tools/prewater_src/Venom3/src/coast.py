"""Append the tour to the V8 mod's quest list and provide a private stage descriptor."""
from fields import *
from hashlib import sha256
from runtime import asm,relative,UNLOCK
from tour import Q
V8='2e34fa1d1ebf87e0ca1eedb5b81760e9b48e1295badb881bb1f1d57a40dfd738'
COAST=0x24de00
def connections():
    bits=[0]*13
    for u,v,*rest in paths(ELF.read_bytes()):bits[u]|=1<<v
    return bits
def patch(raw,zoom):
    assert sha256(raw).hexdigest()==V8
    b=bytearray(raw)
    def put(at,src,old=None):
        chunk=src if isinstance(src,bytes) else asm(at,src)
        prior=asm(at,old) if old else bytes(len(chunk))
        assert len(prior)==len(chunk) and b[256+at:256+at+len(chunk)]==prior,hex(at)
        b[256+at:256+at+len(chunk)]=chunk
    def hook(at,orig,target,body):
        put(at,f'b {target}',orig)
        put(target,body)
    ids=0x17a03c
    assert struct.unpack_from('<16H',raw,256+ids)==tuple(UNLOCK)
    put(0x17a004,'mov r3,#17','mov r3,#16')
    put(ids+32,struct.pack('<H',Q))
    hook(0x17a100,'ldr r1,[r0,#8]',0x17c200,f"""
        ldr r1,[r0,#8]
        movw r2,#{Q}
        cmp r1,r2
        movweq r1,#11199
        b 0x17a104
    """)
    hook(0x17a210,'movw r2,#11199',0x17c240,f"""
        movw r2,#{Q}
        cmp r0,r2
        movweq r0,#11199
        movw r2,#11199
        b 0x17a214
    """)
    hook(0x17a300,'ldr r7,[r1,#8]',0x17c280,f"""
        ldr r7,[r1,#8]
        movw r3,#{Q}
        cmp r7,r3
        bne 0x17a304
        mov r7,#132
        str r7,[r0]
        b 0x158980
    """)
    # Kind 48 is the enemy ARC request. Only change the path parameter
    # after the original DE handler. GU still spawns 0x1028 and looks up
    # the same internal model, PEL, PSL, sound and motion resources.
    hook(0x17a414,'cmp r6,#0x31',0x17c900,f"""
        cmp r6,#48
        bne stage
        ldr r1,[r4,#12]
        uxth r2,r1
        movw r3,#0x1028
        cmp r2,r3
        bne 0x17a45c
        bl 0x108c0
        movw r1,#{Q}
        cmp r0,r1
        bne 0x17a45c
        ldr r1,[r4,#12]
        orr r1,r1,#0xd00
        str r1,[r4,#12]
        b 0x17a45c
    stage:
        cmp r6,#0x31
        b 0x17a418
    """)
    hook(0x17a44c,'movw r1,#11199',0x17c2c0,f"""
        movw r1,#{Q}
        cmp r0,r1
        moveq r0,#42
        streq r0,[r4,#12]
        beq 0x17a45c
        movw r1,#11199
        b 0x17a450
    """)
    hook(0x17a544,'movw r1,#11199',0x17c300,f"""
        movw r1,#{Q}
        cmp r0,r1
        movwne r1,#11199
        bne 0x17a548
        ldr r2,[r4]
    """+relative('r3',0x17c314,0x17c380)+'b 0x17a558')
    assert len(zoom)==12
    put(0x17c380,b''.join(struct.pack('<fhh',*v) for v in zoom))
    hook(0x17a7a0,'pop {r4-r8,pc}',0x17c400,f"""
        movw r1,#11198
        cmp r5,r1
        cmpeq r6,#11
        bne done
        movw r3,#0xa50c
        movt r3,#0x3b
        add r3,r8,r3
        mov r0,r4
        movw r1,#{Q}
        blx r3
        cmp r0,#0
        beq done
        movw r3,#0xb848
        movt r3,#0x39
        add r3,r8,r3
        mov r1,#0
        blx r3
        cmp r0,#0
        beq done
        ldr r1,[r0,#8]
        movw r2,#{Q}
        cmp r1,r2
        bne done
        ldrb r2,[r0,#14]
        cmp r2,#11
        ldrbeq r3,[r0,#12]
        cmpeq r3,#3
        bne done
        mov r3,r0
        mov r0,r4
        blx r7
    done:
        pop {{r4-r8,pc}}
    """)
    # Stage 5 has a 60,000-unit full map. The Cafe m05 atlas is 50,000
    # units. Scale offsets and local player movement together, only on Q.
    put(0x1140,'bl 0x17c600','bl 0x1b420')
    put(0x17c600,f"""
        push {{r4-r6,lr}}
        mov r4,r0
        ldr r6,[r4]
        bl 0x1b420
        mov r5,r0
        ldr r2,[r4]
        cmp r2,#0
        cmpne r2,r6
        beq done
        ldr r1,[r4,#16]
        ldr r0,[r1,#0x94]
        cmp r0,#5
        bne done
        bl 0x108c0
        movw r1,#{Q}
        cmp r0,r1
        bne done
        ldr r2,[r4]
        movw r1,#0x999a
        movt r1,#0x3f99
        str r1,[r2,#52]
        str r1,[r2,#56]
    done:
        mov r0,r5
        pop {{r4-r6,pc}}
    """)
    # V8's fifteen 32-byte transition timers occupy 0x24db00..0x24dcdf.
    assert COAST>=0x24db00+32*15 and COAST+256<=sum(struct.unpack_from('<3I',raw,52))

    assert struct.unpack_from('<I',raw,60)[0]==0x137c0
    hook(0x17aa00,'cmp r0,#0',0x17c500,f"""
        movw r2,#{Q}
        cmp r4,r2
        bne previous
        cmp r0,#0
        beq done
    """+relative('r1',0x17c514,COAST)+"""
        ldr r2,[r1]
        cmp r2,#0
        bne ready
        mov r2,#252
    copy:
        ldr ip,[r0,r2]
        str ip,[r1,r2]
        subs r2,r2,#4
        bne copy
        mov r2,#42
        strb r2,[r1,#5]
        mov r2,#0
        strb r2,[r1,#6]
        adr r3,masks
        add r5,r1,#130
        mov r2,#26
    fill:
        ldrh ip,[r3],#2
        strh ip,[r5],#2
        subs r2,r2,#2
        bne fill
        ldr r2,[r0]
        dmb ish
        str r2,[r1]
    ready:
        dmb ish
        mov r0,r1
    done:
        pop {r4,r5,fp,pc}
    previous:
        cmp r0,#0
        b 0x17aa04
    masks:
        .short """+','.join(map(str,connections())))
    # The existing DE wrapper at 0x5fb8 serves GU's PEL c (kind 3)
    # effects. r0 points at saved r0..r5,ip,lr and the previous stack.
    # DE em068_01_pslc_c uses [r0+64] for the request. Always continue
    # through its original handler, including the other species' handlers.
    # ems040_00c list 1 IDs 0,5,6,40..42 are ground bursts. In the three
    # corresponding GU emitters the ground mask 8 holds the molten units.
    put(0x5fc4,'bl 0x17c800','bl 0xac228')
    put(0x17c800,f"""
        ldr r1,[r0,#20]
        cmp r1,#0
        beq original
        movw r2,#0xb5f0
        ldrh r2,[r1,r2]
        movw r3,#0x1028
        cmp r2,r3
        bne original
        movw r2,#0x1054
        ldrb r2,[r1,r2]
        cmp r2,#7
        cmpne r2,#9
        bne original
        ldr r1,[r0,#8]
        cmp r1,#0
        beq original
        ldr r2,[r0,#12]
        cmp r2,#32
        bhs original
        add r1,r1,r2,lsl #1
        ldrh r1,[r1,#4]
        cmp r1,#0
        cmpne r1,#5
        cmpne r1,#6
        beq iscontact
        sub r1,r1,#40
        cmp r1,#2
        bhi original
    iscontact:
        push {{r4,lr}}
        mov r4,r0
        bl 0x108c0
        movw r2,#{Q}
        cmp r0,r2
        mov r0,r4
        pop {{r4,lr}}
        bne original
        ldr r1,[r0,#64]
        cmp r1,#0
        beq original
        ldr r2,[r1,#0x14]
        orr r2,r2,#0x80000
        str r2,[r1,#0x14]
        mov r2,#9
        str r2,[r1,#0x6c]
    original:
        b 0xac228
    """)
    for j in range(3):
        p,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[p:p+n]).digest()
    assert len(raw)==len(b)
    return bytes(b)
