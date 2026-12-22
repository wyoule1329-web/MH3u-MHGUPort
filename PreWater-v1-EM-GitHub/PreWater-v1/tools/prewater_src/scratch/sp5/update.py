from pathlib import Path
f=Path('Sandy-Plains-v5/src/runtime.py')
s=f.read_text().replace('HUNTS={11290:11201,11291:11405,11292:11405}',"""from roster import RANK,OWN
HUNTS={q:{11:11102,12:11201,13:11301,14:11405}[r] for q,r in RANK.items()}
assert sorted(HUNTS)==list(range(11278,11293))""")
i=s.index("    return ",s.index('def match'));j=s.index('ASM=',i)
s=s[:i]+'''    return f'movw {tmp},#11278\\nsub {tmp},{reg},{tmp}\\ncmp {tmp},#14\\nmovwls {reg},#{Q}\\n'
''' +s[j:]
s=s.replace('assert len(data)<=256','assert len(data)<=(1024 if at==0x17b000 else 256)')
i=s.index('    emit(0x17a000');j=s.index('    # Resolve',i)
s=s[:i]+'''    emit(0x17a000,"""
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
''' +s[j:]
s=s.replace('        bl 0x17a800\n        movw r1,#{Q}', '''        bl 0x108c0
        movw r1,#11279
        cmp r0,r1
        cmpeq r6,#58
        bne regular
        ldr r1,[r4,#32]
        sub r1,r1,#6
        cmp r1,#2
        movls r1,#41
        strls r1,[r4,#12]
        bls done
    regular:
    """+match('r0','r1')+f"""
        movw r1,#{Q}''',1)
i=s.index('    emit(0x17a900');j=s.index('    # Leave',i)
s=s[:i]+'''    emit(0x17a900,"""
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
''' +s[j:]
s=s.replace('0x12cc0','0x137c0')
i=s.index('    select=');j=s.index('    emit(0x17aa00',i)
s=s[:i]+'''    select="mov r1,r4\\n"+match('r1','r2')+f'movw r2,#{Q}\\ncmp r1,r2\\nbeq local\\n'
''' +s[j:]
s=s.replace('        ldr r2,[r0]\n        dmb ish','        bl 0x17ac00\n        ldr r2,[r0]\n        dmb ish')
i=s.index('    emit(0x17ab00');j=s.index('    for j in range(3):',i)
s=s[:i]+'''    emit(0x17ab00,"""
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
    emit(0x17ac00,"push {r0-r8,lr}\\n"+relative('r3',0x17ac04,0x17b000)+relative('r4',0x17ac10,0x1b1000)+f"""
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
''' +s[j:]
f.write_text(s)
