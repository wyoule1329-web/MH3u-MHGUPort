"""Add checks at DE's existing area movement hooks. No changes to the game executable."""
import struct
from roster import SPEC

ACTIVE=0x17b200
LUT=0x17bc00
STATE=0x24db00
INIT=0x17b300
FOLLOW=0x17b800
# Module hook call, DE handler, local wrapper, expected move type, after transfer.
GATES=[(0x2be8,0x468d8,0x17b400,2,False),   # edge -> GU walk transfer
       (0x2c50,0x44f94,0x17b500,2,True),    # arrival -> GU phase-2 finish
       (0x2cb8,0x4503c,0x17b600,4,False),   # dig -> no extra burrowed walk
       (0x2d20,0x450ec,0x17b700,9,False)]   # dive -> GU re-emergence

def install(link,emit,relative):
    import huntroutes as h,extras as ex
    # route_c contains an inlined copy of the alias lookup. Its cached
    # ordinal always expands to the stock Dunes descriptor. Rejoin the
    # common (extended) descriptor after validating the host stage. At
    # 0x113a0 r5 holds the live quest, r8 the descriptor, r1 the game base.
    link(0x113a0,'ldr r2,[r8,#0x9c]','b 0x17c000')
    emit(0x17c000,"""
        movw r2,#11278
        sub r2,r5,r2
        cmp r2,#14
        bhi stock
        push {r0-r3,ip,lr}
        bl 0x10d38
        cmp r0,#0
        movne r8,r0
        pop {r0-r3,ip,lr}
    stock:
        ldr r2,[r8,#0x9c]
        b 0x113a4
    """)
    rows=[]
    for q,(m,donor,tid,actor,*_) in sorted(SPEC.items()):
        adj=h.links(ex.actor(m))
        assert q==11278+len(rows)
        rows.append(struct.pack('<16H',tid,actor,*[h.mask(adj.get(i,())) for i in range(14)]))
    emit(LUT,b''.join(rows))
    # Return a private per-target clock only for this species, stage and
    # permitted one-hop pair. r4 enemy, r5 0=outgoing or 1=incoming.
    emit(0x17b180,relative('r1',0x17b180,LUT)+relative('r2',0x17b18c,STATE)+"""
        add r1,r1,r0,lsl #5
        add r0,r2,r0,lsl #5
        bx lr
    """)
    emit(ACTIVE,"""
        push {r6,lr}
        cmp r4,#0
        beq reject
        add r6,r4,#0x1000
        ldrb r2,[r6,#0x53]
        cmp r2,#5
        bne reject
        bl 0x108c0
        movw r1,#11278
        sub r0,r0,r1
        cmp r0,#14
        bhi reject
        bl 0x17b180
        movw r2,#0xb5f0
        add r2,r4,r2
        ldrb r3,[r2,#7]
        cmp r3,#0
        bne reject
        ldrh r2,[r2]
        ldrh r3,[r1]
        cmp r2,r3
        ldrhne r3,[r1,#2]
        cmpne r2,r3
        bne reject
        add r2,r4,#0x7000
        ldrb r3,[r2,#0x3f0]
        cmp r3,#1
        bne reject
        ldrb r3,[r6,#0x54]
        cmp r5,#0
        ldrbeq r2,[r2,#0x3f8]
        ldrbne r2,[r2,#0x3f7]
        cmp r3,#10
        cmpls r2,#10
        bhi reject
        add r1,r1,r3,lsl #1
        ldrh r1,[r1,#4]
        mov r3,#1
        tst r1,r3,lsl r2
        popne {r6,pc}
    reject:
        mov r0,#0
        pop {r6,pc}
    """)
    # Drop any earlier clock when setting up a new move. Preserve DE's own
    # type selection and scripts. Hook ABI is a pointer to a saved frame.
    link(0x2640,'bl 0x19578',f'bl {INIT:#x}')
    emit(INIT,"""
        push {r4-r6,lr}
        mov r6,r0
        ldr r4,[r6,#16]
        mov r5,#0
        bl 0x17b200
        cmp r0,#0
        strne r5,[r0]
        mov r0,r6
        pop {r4-r6,lr}
        b 0x19578
    """)
    for site,de,wrapper,kind,arrival in GATES:
        link(site,f'bl {de:#x}',f'bl {wrapper:#x}')
        emit(wrapper,f"""
            push {{r4-r6,lr}}
            mov r6,r0
            ldr r4,[r6,#16]
            mov r5,#{int(arrival)}
            bl 0x17b200
            cmp r0,#0
            beq original
            movw r1,#0xba4e
            ldrh r1,[r4,r1]
            cmp r1,#{kind}
            bne original
            mov r0,#1
            pop {{r4-r6,pc}}
        original:
            mov r0,r6
            pop {{r4-r6,lr}}
            b {de:#x}
        """)
    # GU 0x97130 is the active path follower, not the decision to leave.
    # Match the DE route-end contract. Signal arrival to the caller only
    # while following an exit. Never write the area, position or AI request.
    link(0x2760,'bl 0x411d4',f'bl {FOLLOW:#x}')
    emit(FOLLOW,"""
        push {r4-r8,lr}
        mov r6,r0
        ldr r4,[r6]
        mov r5,#0
        bl 0x17b200
        cmp r0,#0
        beq original
        mov r7,r0
        add r1,r4,#0x7000
        ldrb r0,[r1,#0x420]
        cmp r0,#0
        beq original
        movw r8,#0xba44
        add r8,r4,r8
        ldrh r0,[r8,#10]
        cmp r0,#9
        bhi original
        movw r2,#0x22e
        mov r3,#1
        tst r2,r3,lsl r0
        beq original
        ldrb r2,[r8,#12]
        cmp r2,#0
        bne original
        ldrb r2,[r8,#13]
        cmp r2,#1
        bne original
        ldr r3,[r8]
        tst r3,#0x100
        bne original
        add r2,r4,#0x1000
        ldrb ip,[r2,#0x54]
        orr r0,r0,ip,lsl #8
        ldrb ip,[r1,#0x3f8]
        orr r0,r0,ip,lsl #16
        ldr r2,[r2,#0x428]
        cmp r2,#0
        beq original
        vldr s0,[r4,#28]
        vcmp.f32 s0,#0
        vmrs APSR_nzcv,fpscr
        ble original
        vldr s2,[r2,#64]
        vldr s3,[r8,#-100]
        vsub.f32 s2,s2,s3
        vldr s4,[r2,#72]
        vldr s5,[r8,#-92]
        vsub.f32 s4,s4,s5
        vmul.f32 s2,s2,s2
        vmla.f32 s2,s4,s4
        vsqrt.f32 s2,s2
        vcmp.f32 s2,s2
        vmrs APSR_nzcv,fpscr
        bvs original
        vldr s3,[r2,#68]
        vldr s5,[r8,#-96]
        vsub.f32 s3,s3,s5
        vabs.f32 s3,s3
        movw r1,#300
        vmov s5,r1
        vcvt.f32.u32 s5,s5
        vcmp.f32 s3,s5
        vmrs APSR_nzcv,fpscr
        bhi time
        movw r1,#480
        vmov s3,r1
        vcvt.f32.u32 s3,s3
        vcmp.f32 s2,s3
        vmrs APSR_nzcv,fpscr
        bls reached
    time:
        ldr r1,[r7]
        cmp r1,r4
        ldreq r1,[r7,#4]
        cmpeq r1,r0
        bne gain
        vldr s3,[r7,#8]
        vsub.f32 s3,s3,s2
        mov r1,#120
        vmov s4,r1
        vcvt.f32.u32 s4,s4
        vcmp.f32 s3,s4
        vmrs APSR_nzcv,fpscr
        bge gain
        vldr s3,[r7,#12]
        vadd.f32 s3,s3,s0
        vstr s3,[r7,#12]
        movw r1,#1500
        vmov s4,r1
        vcvt.f32.u32 s4,s4
        vcmp.f32 s2,s4
        vmrs APSR_nzcv,fpscr
        bls near
        vadd.f32 s5,s5,s5
    near:
        vcmp.f32 s3,s5
        vmrs APSR_nzcv,fpscr
        blt original
    reached:
        bic r3,r3,#32
        str r3,[r8]
        str r5,[r7]
        mov r0,#1
        str r0,[r6]
        pop {r4-r8,pc}
    gain:
        str r4,[r7]
        str r0,[r7,#4]
        vstr s2,[r7,#8]
        str r5,[r7,#12]
    original:
        mov r0,r6
        pop {r4-r8,lr}
        b 0x411d4
    """)
