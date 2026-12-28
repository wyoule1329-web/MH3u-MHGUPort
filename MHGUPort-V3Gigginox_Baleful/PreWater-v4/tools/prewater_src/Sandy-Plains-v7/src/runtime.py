"""Quest-scoped extension for the supplied MH3uPort subsdk1 only. ARMv7, little endian."""
from hashlib import sha256
import struct
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

ORIGINAL='ff5f9196f040cc8b24de3654beb43be116a118604bad28f9687567d4dd5fe939'
Q=11199
CTX=0x24d348
from roster import RANK,OWN
HUNTS={q:{11:11102,12:11201,13:11301,14:11405}[r] for q,r in RANK.items()}
assert sorted(HUNTS)==list(range(11278,11293))
UNLOCK={Q:11102,**HUNTS}
BLACK=11292
SAND=0x24d400
# Keep quest IDs in the free group-11 range. Board rank comes from questData.
def match(reg,tmp):
    return f'movw {tmp},#11278\nsub {tmp},{reg},{tmp}\ncmp {tmp},#14\nmovwls {reg},#{Q}\n'
ASM=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(addr,src):
    return bytes(ASM.asm(src,addr)[0])

def relative(reg,here,target):
    delta=(target-here-16)&0xffffffff
    return f'movw {reg}, #{delta & 65535}\nmovt {reg}, #{delta>>16}\nadd {reg}, pc, {reg}\n'
def patch(raw,zoom):
    assert sha256(raw).hexdigest()==ORIGINAL
    b=bytearray(raw)
    def link(at,expect,code):
        assert b[256+at:260+at]==asm(at,expect),hex(at)
        b[256+at:260+at]=asm(at,code)
    def emit(at,src):
        data=src if type(src)==bytes else asm(at,src)
        assert len(data)<=(1024 if at in (0x17b000,0x17b800,0x17bc00) else 256) and not any(b[256+at:256+at+len(data)])
        b[256+at:256+at+len(data)]=data
    # Add after the last v5 entry. Never modify older completion indices.
    link(0x178024,'ldr r0,[sp,#16]','b 0x17a000')
    emit(0x17a000,"""
        adr r2,ids
        mov r3,#16
    next:
        ldrh r0,[r2],#2
        str r0,[r8,r5,lsl #2]
        mov r0,#0
        strb r0,[r4,r5]
        sub r1,fp,#0x400
        sub r1,r1,#0xf8
        mov r0,#1
        strb r0,[r1,r5]
        add r5,r5,#1
        subs r3,r3,#1
        bne next
        ldr r0,[sp,#16]
        b 0x152380
    ids:
        .short """+','.join(map(str,UNLOCK)))
    link(0x12cc,'bl 0x178200','bl 0x17a100')
    prefix=f"""
        ldr r1,[r0,#8]
        movw r2,#{Q}
        cmp r1,r2
        movweq r1,#11102
        beq unlock
        movw r2,#11278
        sub r2,r1,r2
        cmp r2,#14
        bhi 0x178200
        adr r3,anchors
        add r2,r2,r2
        ldrh r1,[r3,r2]
    unlock:
        push {{r4,lr}}
        ldr r4,[r0,#4]
    """
    emit(0x17a100,prefix+relative('r3',0x17a138,0x1b1000)+"""
        ldr r3,[r3]
        movw r2,#0x2174
        movt r2,#0x3b
        add r3,r3,r2
        mov r0,#0
        blx r3
        strb r0,[r4]
        mov r0,#1
        pop {r4,pc}
    anchors:
        .short """+','.join(str(HUNTS[q]) for q in sorted(HUNTS)))
    # Resolve the 12-area descriptor. Asset redirect is isolated to these IDs.
    link(0x10b18,'b 0x178400','b 0x17a200')
    emit(0x17a200,match("r0","r2")+f"""
        movw r2,#{Q}
        cmp r0,r2
        movweq r0,#11399
        b 0x178400
    """)
    link(0x15888c,'b 0x178600','b 0x17a300')
    emit(0x17a300,f"""
        ldr r7,[r1,#8]
    """+match("r7","r3")+f"""
        movw r3,#{Q}
        cmp r7,r3
        bne 0x178600
        mov r7,#131
        str r7,[r0]
        b 0x158980
    """)
    link(0x10b0,'bl 0x178800','bl 0x17a400')
    emit(0x17a400,f"""
        push {{r4-r6,lr}}
        mov r4,r0
        bl 0x178800
        mov r5,r0
        ldr r6,[r4,#8]
        cmp r6,#49
        cmpne r6,#55
        cmpne r6,#54
        cmpne r6,#56
        cmpne r6,#58
        bne done
        ldr r0,[r4,#12]
        cmp r0,#32
        bne done
        bl 0x108c0
    """+match('r0','r1')+f"""
        movw r1,#{Q}
        cmp r0,r1
        moveq r0,#40
        streq r0,[r4,#12]
    done:
        mov r0,r5
        pop {{r4-r6,pc}}
    """)
    link(0x10f8,'bl 0x179800','bl 0x17a500')
    emit(0x17a500,f"""
        push {{r4-r6,lr}}
        mov r4,r0
        ldr r6,[r4]
        bl 0x179800
        mov r5,r0
        ldr r2,[r4]
        cmp r2,#0
        cmpne r2,r6
        beq done
        ldr r1,[r4,#16]
        ldr r0,[r1,#0x94]
        cmp r0,#5
        bne done
        ldr r6,[r1,#0x98]
        cmp r6,#12
        bhs done
        bl 0x17a800
        movw r1,#{Q}
        cmp r0,r1
        bne done
        ldr r2,[r4]
        add r3,pc,#0xa4
        add r3,r3,r6,lsl #3
        ldm r3,{{r0,r1}}
        str r0,[r2,#44]
        str r1,[r2,#48]
    done:
        mov r0,r5
        pop {{r4-r6,pc}}
    """)
    emit(0x17a600,b''.join(struct.pack('<fhh',*row) for row in zoom))
    # Insert Sandy Plains when the mod places its G1 Tundra tour. Call GU's
    # regular board_put in the same guarded pass, preserving its deduplication.
    # The save table is appended separately and keeps the v1 sequence.
    link(0x153758,'blx ip','bl 0x17a700')
    emit(0x17a700,f"""
        push {{r4-r8,lr}}
        mov r4,r0
        mov r5,r1
        mov r6,r2
        mov r7,ip
        blx ip
        movw r1,#11198
        cmp r5,r1
        cmpeq r6,#11
        bne finish
        movw r8,#0xb318
        movt r8,#0x3b
        sub r8,r7,r8
        movw r3,#0xa50c
        movt r3,#0x3b
        add r3,r8,r3
        mov r0,r4
        movw r1,#{Q}
        blx r3
        cmp r0,#0
        beq finish
        movw r3,#0xb848
        movt r3,#0x39
        add r3,r8,r3
        mov r1,#0
        blx r3
        cmp r0,#0
        beq finish
        ldr r1,[r0,#8]
        movw r2,#{Q}
        cmp r1,r2
        bne finish
        ldrb r2,[r0,#14]
        cmp r2,#11
        ldrbeq r3,[r0,#12]
        cmpeq r3,#3
        bne finish
        mov r3,r0
        mov r0,r4
        blx r7
    finish:
        pop {{r4-r8,pc}}
    """)
    emit(0x17a800,"push {r4,lr}\nbl 0x108c0\n"+match('r0','r1')+"pop {r4,pc}")
    # Only the owner lookup borrows Black Diablos' existing slot. This
    # selects the installed DE stand-in without reordering its save entries.
    link(0x10908,'cmp r0,#0','b 0x17a900')
    emit(0x17a900,"""
        movw r2,#11278
        sub r2,r0,r2
        cmp r2,#14
        bhi original
        adr r3,owners
        add r2,r2,r2
        ldrh r0,[r3,r2]
    original:
        cmp r0,#0
        b 0x1090c
    owners:
        .short """+','.join(str(OWN.get(q,q)) for q in sorted(HUNTS)))
    # Leave the ordinal-based cache untouched. Give the active stage queries
    # their own descriptor, so Dunes Night's AR4U moves cannot override the
    # Sandy Plains hop tables. The hash routes and pointers stay relocated.
    from fields import ELF,paths
    assert struct.unpack_from('<I',b,60)[0]==0x12b28
    struct.pack_into('<I',b,60,0x137c0)
    links=[0]*13
    for u,v,*_ in paths(ELF.read_bytes()):links[u]|=1<<v
    links[4]|=1<<9
    links[9]|=1<<4
    link(0x10e10,'pop {r4,r5,fp,pc}','b 0x17aa00')
    select="mov r1,r4\n"+match('r1','r2')+f'movw r2,#{Q}\ncmp r1,r2\nbeq local\n'
    emit(0x17aa00,"cmp r0,#0\nbeq done\n"+select+"""
        b done
    local:
        movw r1,#0x4510
        movt r1,#9
        add r1,r0,r1
        ldr r2,[r1]
        cmp r2,#0
        bne ready
        mov r2,#252
    copy:
        ldr ip,[r0,r2]
        str ip,[r1,r2]
        subs r2,r2,#4
        bne copy
        mov r2,#40
        strb r2,[r1,#5]
        mov r2,#64
        strb r2,[r1,#6]
        movw r2,#1024
        strh r2,[r1,#126]
        movw r2,#257
        strh r2,[r1,#128]
        adr r3,masks
        add r5,r1,#130
        mov r2,#26
    masks_copy:
        ldrh ip,[r3],#2
        strh ip,[r5],#2
        subs r2,r2,#2
        bne masks_copy
        bl 0x17ac00
        ldr r2,[r0]
        dmb ish
        str r2,[r1]
    ready:
        dmb ish
        mov r0,r1
    done:
        pop {r4,r5,fp,pc}
    masks:
        .short """+','.join(map(str,links)))
    # The GU board reads the rank byte, but its completion awards infer
    # rank from the quest number. Correct only the two G4 hunts here.
    link(0x1878,'bl 0x178e00','bl 0x17ab00')
    emit(0x17ab00,"""
        ldr r1,[r0]
        cmp r1,#112
        bne 0x178e00
        ldr r1,[r0,#16]
        sub r1,r1,#78
        cmp r1,#14
        bhi 0x178e00
        adr r2,ranks
        ldrb r1,[r2,r1]
        str r1,[r0,#8]
        mov r0,#0
        bx lr
    ranks:
        .byte """+','.join(str(112-RANK[q]) for q in sorted(HUNTS)))
    # Append the new route selectors to a private copy of the m32 selectors.
    # Read native manifest IDs from GU's own registry after relocation.
    from extras import selectors
    table=selectors()
    emit(0x17b000,table)
    emit(0x17ac00,"push {r0-r8,lr}\n"+relative('r3',0x17ac04,0x17b000)+relative('r4',0x17ac10,0x1b1000)+f"""
        ldr r4,[r4]
        add r2,r1,#256
        str r2,[r1,#160]
        mov r5,#{len(table)//16+61}
        str r5,[r1,#156]
        ldr r6,[r0,#160]
        mov r5,#244
    old:
        ldr r7,[r6],#4
        str r7,[r2],#4
        subs r5,r5,#1
        bne old
        mov r5,#{len(table)//16}
    extra:
        ldr r6,[r3],#4
        cmp r6,#0
        bpl got
        rsb r6,r6,#0
        movw r7,#0x7ea4
        movt r7,#0x159
        add r7,r7,r4
        mov r8,#137
    find:
        ldr r0,[r7],#8
        cmp r0,r6,lsr #8
        beq found
        subs r8,r8,#1
        bne find
        mvn r6,#0
        b got
    found:
        ldr r0,[r7,#-4]
        movw r7,#0x2a68
        movt r7,#0x173
        add r7,r7,r4
        ldr r7,[r7,r0,lsl #2]
        and r6,r6,#255
        ldr r6,[r7,r6,lsl #2]
    got:
        str r6,[r2],#4
        ldmia r3!,{{r6,r7,r8}}
        stmia r2!,{{r6,r7,r8}}
        subs r5,r5,#1
        bne extra
        pop {{r0-r8,pc}}
    """)
    # The quest-start broadcast looks up the original stage, even before
    # its private descriptor exists. Hold only slot 6 on Sandy Plains.
    link(0x156664,'ldrb r3,[r0,#6]','b 0x17c100')
    emit(0x17c100,f"""
        push {{r0-r3,ip,lr}}
        bl 0x17a800
        movw r1,#{Q}
        cmp r0,r1
        pop {{r0-r3,ip,lr}}
        ldrbeq r3,[r0,#4]
        cmpeq r3,#5
        moveq r3,#64
        ldrbne r3,[r0,#6]
        b 0x156668
    """)
    import handoff
    handoff.install(link,emit,relative)
    for j in range(3):
        p,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[p:p+n]).digest()
    assert len(raw)==len(b)
    return bytes(b)
