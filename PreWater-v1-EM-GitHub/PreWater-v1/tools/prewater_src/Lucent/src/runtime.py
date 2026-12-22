"""Quest-scoped extension for the supplied MH3uPort subsdk1 only. ARMv7, little endian."""
from hashlib import sha256
import struct
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

ORIGINAL='e96ce568316a04ebabff09486ba2f2eb2f050abc4cc8db1b1fae8bfda35a78e3'
Q=11369
CTX=0x24d348
ASM=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(addr,src):
    return bytes(ASM.asm(src,addr)[0])

def relative(reg,here,target):
    delta=(target-here-16)&0xffffffff
    return f'movw {reg}, #{delta & 65535}\nmovt {reg}, #{delta>>16}\nadd {reg}, pc, {reg}\n'

def extend(raw):
    if sha256(raw).hexdigest()!=ORIGINAL:
        raise ValueError('Expected the custom MH3uPort module. Do not use stock 6.0.1 or another build.')
    b=bytearray(raw)
    def word(p):return struct.unpack_from('<I',b,p)[0]
    def emit(at,src):
        blob=asm(at,src)
        assert len(blob)<=0x200 and not any(b[256+at:256+at+len(blob)])
        b[256+at:256+at+len(blob)]=blob
    def attach(at,where,expected,call=False):
        assert b[at+256:at+260]==asm(at,expected),hex(at)
        b[at+256:at+260]=asm(at,('bl ' if call else 'b ')+hex(where))
    # Add one entry after the mod's entire block. No old completion index moves.
    attach(0x15237c,0x178000,'ldr r0,[sp,#16]')
    emit(0x178000,f"""
        movw r0, #{Q}
        str r0, [r8, r5, lsl #2]
        mov r0,#0
        strb r0,[r4,r5]
        sub r1,fp,#0x400
        sub r1,r1,#0xf8
        mov r0,#1
        strb r0,[r1,r5]
        add r5,r5,#1
        ldr r0,[sp,#16]
        b 0x152380
    """)
    # Ask GU about a regular G4 hunt for the unlock condition. Every other ID
    # takes the original handler, including the nested 11405 check.
    attach(0x12cc,0x178200,'bl 0x11c2c',True)
    emit(0x178200,f"""
        ldr r1,[r0,#8]
        movw r2,#{Q}
        cmp r1,r2
        bne 0x11c2c
        push {{r4,lr}}
        ldr r4,[r0,#4]
    """+relative('r3',0x178218,0x1b1000)+"""
        ldr r3,[r3]
        movw r2,#0x2174
        movt r2,#0x3b
        add r3,r3,r2
        mov r0,#0
        movw r1,#11405
        blx r3
        strb r0,[r4]
        mov r0,#1
        pop {r4,pc}
    """)
    # Select the same Tower Summit stage descriptor as q11153. Its alias is
    # m18 -> m34. This does not change the quest record or the current quest ID.
    attach(0x10b18,0x178400,'push {r4,r5,fp,lr}')
    emit(0x178400,f"""
        movw r2,#{Q}
        cmp r0,r2
        movweq r0,#11153
        push {{r4,r5,fp,lr}}
        b 0x10b1c
    """)
    attach(0x15888c,0x178600,'ldr r7,[r1,#8]')
    emit(0x178600,f"""
        ldr r7,[r1,#8]
        movw r3,#{Q}
        cmp r7,r3
        bne 0x158890
        mov r7,#130
        str r7,[r0]
        b 0x158980
    """)
    # Run the existing path handler first. Only enemy and stage geometry
    # requests change. m34 keeps supplying the UI, music and stage metadata.
    attach(0x10b0,0x178800,'bl 0x188c4',True)
    emit(0x178800,f"""
        push {{r4,r5,r6,lr}}
        mov r4,r0
        bl 0x188c4
        mov r5,r0
        ldr r6,[r4,#8]
        cmp r6,#48
        cmpne r6,#56
        cmpne r6,#58
        bne finish
        bl 0x108c0
        movw r1,#{Q}
        cmp r0,r1
        bne finish
        ldr r0,[r4,#12]
        cmp r6,#48
        bne tower
        uxth r1,r0
        cmp r1,#37
        orreq r0,r0,#0x200
        b store
    tower:
        cmp r0,#34
        moveq r0,#39
    store:
        str r0,[r4,#12]
    finish:
        mov r0,r5
        pop {{r4,r5,r6,pc}}
    """)
    # 32 extra bytes after this NSO's own BSS for one monster. No save data.
    assert word(0x3c)==0x12b08 and word(0x118)+12==CTX
    struct.pack_into('<I',b,0x3c,word(0x3c)+32)
    struct.pack_into('<I',b,0x118,word(0x118)+32)
    # Restore visibility before the next normal parts update. Other entities
    # never dereference the tracked actor. GU still owns all broken-part state.
    attach(0x7d3c,0x178a00,'bl 0x2deb0',True)
    emit(0x178a00,relative('r3',0x178a00,CTX)+"""
        ldr r1,[r0]
        cmp r1,#0
        beq old
        ldr r2,[r3]
        cmp r1,r2
        bne old
        mov r2,#0
        str r2,[r3]
        movw r2,#0xb5f0
        ldrh r2,[r1,r2]
        cmp r2,#37
        bne old
        ldr r2,[r3,#4]
        str r2,[r1,#0x110]
        ldr r2,[r3,#8]
        str r2,[r1,#0x11c]
    old:
        b 0x2deb0
    """)
    # After the engine's two parts passes, preserve eyes (groups 7/8).
    # During combat cloak for at most 27 movement ticks or 8 attack windup
    # ticks. A reaction, knockdown, death or idle action is always visible.
    attach(0x82dc,0x178c00,'bl 0x32ad8',True)
    emit(0x178c00,f"""
        push {{r4,r5,r6,lr}}
        ldr r4,[r0,#16]
        bl 0x32ad8
        mov r5,r0
        cmp r4,#0
        beq done
        movw r1,#0xb5f0
        ldrh r1,[r4,r1]
        cmp r1,#37
        bne done
        bl 0x108c0
        movw r1,#{Q}
        cmp r0,r1
        bne done
        movw r1,#0x1428
        ldr r1,[r4,r1]
        cmp r1,#0
        beq done
        ldrb r1,[r1,#0x2c0]
        sub r1,r1,#1
        cmp r1,#1
        bhi done
        movw r1,#0x73e0
        add r1,r1,r4
        ldrb r2,[r1]
        ldrh r1,[r1,#8]
        cmp r2,#2
        cmpne r2,#4
        moveq r6,#27
        beq enabled
        cmp r2,#7
        bne done
        mov r6,#8
    enabled:
    """+relative('r3',0x178c84,CTX)+"""
        ldr r2,[r3]
        cmp r2,#0
        bne done
        ldr r2,[r3,#12]
        cmp r1,r2
        strne r1,[r3,#12]
        movne r2,#0
        ldreq r2,[r3,#16]
        cmp r2,r6
        bhs done
        add r2,r2,#1
        str r2,[r3,#16]
        str r4,[r3]
        ldr r1,[r4,#0x110]
        ldr r2,[r4,#0x11c]
        str r1,[r3,#4]
        str r2,[r3,#8]
        movw r0,#0xfe7f
        movt r0,#7
        bic r1,r1,r0
        bic r2,r2,#0x30
        str r1,[r4,#0x110]
        str r2,[r4,#0x11c]
    done:
        mov r0,r5
        pop {r4,r5,r6,pc}
    """)
    # Only the running Lucent hunt changes the Nargacuga display name.
    attach(0x1d78,0x179000,'bl 0xe624',True)
    emit(0x179000,f"""
        ldrh r1,[r0,#4]
        cmp r1,#37
        bne 0xe624
        push {{r4,lr}}
        mov r4,r0
        bl 0x108c0
        movw r2,#{Q}
        cmp r0,r2
        mov r0,r4
        pop {{r4,lr}}
        bne 0xe624
        mov r1,#288
        str r1,[r0]
        mov r0,#1
        bx lr
    """)
    # GU derives the award rank from the numeric ID unless corrected here.
    attach(0x1878,0x178e00,'bl 0x1364c',True)
    emit(0x178e00,f"""
        ldr r1,[r0]
        cmp r1,#{Q//100}
        ldreq r1,[r0,#16]
        cmpeq r1,#{Q%100}
        bne 0x1364c
        mov r1,#{Q//100-14}
        str r1,[r0,#8]
        mov r0,#0
        bx lr
    """)
    assert len(b)==len(raw) and word(12)==0
    for i in range(3):
        pos,_,size=struct.unpack_from('<III',b,16+i*16)
        if any(b[0xa0+i*32:0xc0+i*32]):
            b[0xa0+i*32:0xc0+i*32]=sha256(b[pos:pos+size]).digest()
    return bytes(b)
