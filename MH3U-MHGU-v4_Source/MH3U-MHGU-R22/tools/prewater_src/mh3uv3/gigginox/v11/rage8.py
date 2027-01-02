"""Gigginox G2 v8. Game-specific material controller for the v7 PreWater build."""
import hashlib
import struct
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

NS = 'exefs/subsdk1'
BOSS = 'romfs/nativeNX/arc/enemy/em003_12.arc'
V7 = {NS: '04ee4ef165f9f93ef6191a0589981b1522137de5ee68f231804eb5ae713d8953',
      BOSS: 'e05519771a74e004d168885f43aa156fa06dcea99e5c672c24134cc95ed8578e'}
START = 0x180d80
END = 0x181000
EARLY = 0x175b70
LATE = 0x178f10
LOG = b'Gigginox v8 body material %u (1 enraged, 3 normal), rage state %u\x00'
ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def assemble(pc, text):
    return bytes(ks.asm(text, pc)[0])

def native(offset):
    return f'movw ip, #{offset & 65535}; movt ip, #{offset >> 16}; add ip, ip, r6; blx ip'

def routine():
    # Called only after the existing quest, actor and record guards in both
    # paths. The live model owns slot 1 (the seven ordinary body meshes)
    # and slot 0 (hidden duplicate). No state survives a model replacement.
    # r4 actor, r5 record, r6 main, r7 alternate, r8 visible,
    # r9 desired MRL kind, r10 current visible kind.
    # A missing model, unexpected material pair or unfinished ctor follows
    # the v7 mask path. Do not invoke model functions on these paths.
    setup = '''
        push {r4,r5,r6,r7,r8,r9,r10,lr}
        mov r4,r0
        mov r5,r1
        ldr r2,[r4,#0xfc]
        cmp r2,#2
        blo fallback
        cmp r2,#16
        bhi fallback
        ldr r3,[r4,#0xf8]
        cmp r3,#0
        beq fallback
        ldr r7,[r3]
        ldr r8,[r3,#4]
        cmp r7,#0
        cmpne r8,#0
        beq fallback
        ldr r1,[r7,#0x18]
        ldr r2,[r8,#0x18]
        ubfx r1,r1,#22,#8
        ubfx r10,r2,#22,#8
        cmp r1,#1
        cmpeq r10,#3
        beq match
        cmp r1,#3
        cmpeq r10,#1
        bne fallback
    match:
        ldr r6,got
        ldr r6,[pc,r6]
        ldr r6,[r6]
        mov r0,r4
    '''
    # MHGU rageOn checks rec+0x518. Cover the transition while a remaining
    # rage timer is already ticking and the state byte is still zero.
    # Positive normal floats below 36000.0 only, no NaN, negatives, unrelated
    # states, dead monsters or accumulated anger gauge at record+0x510.
    choose = '''
        mov r9,#3
        ldr r2,[r5,#0x370]
        cmp r2,#0
        ble show
        cmp r0,#0
        movne r9,#1
        bne show
        ldrb r2,[r5,#0x518]
        cmp r2,#0
        bne show
        ldr r2,[r5,#0x514]
        cmp r2,#0x800000
        blo show
        movw r3,#0xa000
        movt r3,#0x470c
        cmp r2,r3
        movlo r9,#1
    show:
        ldr r1,[r4,#0x110]
        bic r1,r1,#0x10000
        orr r1,r1,#1
        str r1,[r4,#0x110]
        cmp r9,r10
        beq done
    '''
    # Keep both materials alive throughout. setMaterial releases the old
    # reference, retains the new one and invalidates cached draws. After the
    # second call each material again has a permanent owner on this model.
    swap = f'''
        mov r0,r8
        {native(0xb04a90)}
        mov r0,r4
        mov r1,r7
        mov r2,#1
        {native(0x890ae8)}
        mov r0,r4
        mov r1,r8
        mov r2,#0
        {native(0x890ae8)}
        mov r0,r8
        ldr ip,[r0]
        ldr ip,[ip,#0x18]
        blx ip
        adr r0,message
        mov r1,r9
        ldrb r2,[r5,#0x518]
        bl #0xec2c
        b done
    fallback:
        ldrb r2,[r5,#0x518]
        ldr r1,[r4,#0x110]
        bic r1,r1,#0x10000
        bic r1,r1,#1
        cmp r2,#1
        orreq r1,r1,#0x10000
        orrne r1,r1,#1
        str r1,[r4,#0x110]
    done:
        pop {{r4,r5,r6,r7,r8,r9,r10,pc}}
    got:
        .word 0x55545741
    message:
    '''
    b = bytearray(assemble(START, setup + native(0x8172c) + '\n' + choose + swap))
    i = b.index(assemble(0, 'ldr r6,[pc,r6]'))
    assert b[-4:] == struct.pack('<I', 0x55545741)
    struct.pack_into('<I', b, len(b)-4, 0x1bd454 - (START+i+8))
    b.extend(LOG)
    b.extend(bytes(-len(b) % 4))
    assert START + len(b) <= END
    return bytes(b)

def patch(original):
    if digest(original) != V7[NS]:
        raise ValueError('Expected the released v7 exefs/subsdk1')
    b = bytearray(original)
    assert b[:4] == b'NSO0'
    assert struct.unpack_from('<3I', b, 16) == (256,0,0x184000)
    code = routine()
    assert not any(b[256+START:256+END])
    b[256+START:256+START+len(code)] = code
    for pc,actor,rec in [(EARLY,'r5','r6'), (LATE,'r4','r7')]:
        old = assemble(pc, f'''
            ldrb r2,[{rec},#0x518]
            ldr r1,[{actor},#0x110]
            bic r1,r1,#0x10000
            bic r1,r1,#1
            cmp r2,#1
            orreq r1,r1,#0x10000
            orrne r1,r1,#1
        ''')
        new = assemble(pc, f'''
            mov r0,{actor}
            mov r1,{rec}
            bl #{START}
            ldr r1,[{actor},#0x110]
            b #{pc+28}
            nop
            nop
        ''')
        assert len(old) == len(new) == 28 and b[256+pc:256+pc+28] == old
        b[256+pc:256+pc+28] = new
    b[160:192] = hashlib.sha256(b[256:0x184100]).digest()
    return bytes(b)
