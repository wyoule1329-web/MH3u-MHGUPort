"""Quest-scoped extension for the supplied MH3uPort subsdk1 only. ARMv7, little endian."""
from hashlib import sha256
import struct
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

ORIGINAL='ff5f9196f040cc8b24de3654beb43be116a118604bad28f9687567d4dd5fe939'
Q=11199
HUNTS={11290:11201,11291:11405,11292:11405}
UNLOCK={Q:11102,**HUNTS}
BLACK=11292
SAND=0x24d400
# Keep quest IDs in the free group-11 range. Board rank comes from questData.
def match(reg,tmp):
    return '\n'.join(f'movw {tmp},#{num}\ncmp {reg},{tmp}\nmovweq {reg},#{Q}' for num in HUNTS)+'\n'

CTX=0x24d348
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
        assert len(data)<=256 and not any(b[256+at:256+at+len(data)])
        b[256+at:256+at+len(data)]=data
    # Add after the last v5 entry. Never modify older completion indices.
    link(0x178024,'ldr r0,[sp,#16]','b 0x17a000')
    emit(0x17a000,"".join(f"""
        movw r0,#{qid}
        str r0,[r8,r5,lsl #2]
        mov r0,#0
        strb r0,[r4,r5]
        sub r1,fp,#0x400
        sub r1,r1,#0xf8
        mov r0,#1
        strb r0,[r1,r5]
        add r5,r5,#1
    """ for qid in UNLOCK)+"""
        ldr r0,[sp,#16]
        b 0x152380
    """)
    # Query a vanilla quest of the same star for availability.
    link(0x12cc,'bl 0x178200','bl 0x17a100')
    cases=''.join(f'movw r2,#{q}\ncmp r1,r2\nmovweq r1,#{ref}\nbeq unlock\n' for q,ref in UNLOCK.items())
    emit(0x17a100,'ldr r1,[r0,#8]\n'+cases+"""
        b 0x178200
    unlock:
        push {r4,lr}
        ldr r4,[r0,#4]
    """+relative('r3',0x17a110+16*len(UNLOCK),0x1b1000)+"""
        ldr r3,[r3]
        movw r2,#0x2174
        movt r2,#0x3b
        add r3,r3,r2
        mov r0,#0
        blx r3
        strb r0,[r4]
        mov r0,#1
        pop {r4,pc}
    """)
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
        bl 0x17a800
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
    emit(0x17a900,f"""
        movw r2,#{BLACK}
        cmp r0,r2
        movweq r0,#11378
        cmp r0,#0
        b 0x1090c
    """)
    # Leave the ordinal-based cache untouched. Give the active stage queries
    # their own descriptor, so Dunes Night's AR4U moves cannot override the
    # Sandy Plains hop tables. The hash routes and pointers stay relocated.
    from fields import ELF,paths
    assert struct.unpack_from('<I',b,60)[0]==0x12b28
    struct.pack_into('<I',b,60,0x12cc0)
    links=[0]*13
    for u,v,*_ in paths(ELF.read_bytes()):links[u]|=1<<v
    links[4]|=1<<9
    links[9]|=1<<4
    link(0x10e10,'pop {r4,r5,fp,pc}','b 0x17aa00')
    select=''.join(f'movw r2,#{q}\ncmp r4,r2\nbeq local\n' for q in UNLOCK)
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
        cmp r1,#91
        cmpne r1,#92
        bne 0x178e00
        mov r1,#98
        str r1,[r0,#8]
        mov r0,#0
        bx lr
    """)
    for j in range(3):
        p,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[p:p+n]).digest()
    assert len(raw)==len(b)
    return bytes(b)
