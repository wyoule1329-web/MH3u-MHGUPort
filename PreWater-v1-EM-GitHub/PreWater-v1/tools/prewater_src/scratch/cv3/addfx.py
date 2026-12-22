from pathlib import Path
d=Path('Coastal-Volcano-v3/src')
f=d/'coast.py';s=f.read_text()
s=s.replace('    for j in range(3):\n        p,_,n=', '''    # The existing DE wrapper at 0x5fb8 serves GU's PEL c (kind 3)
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
        p,_,n=''')
f.write_text(s)
f=d/'climate.py';s=f.read_text().replace('        if t==0x4c0db839:', '''        if t==0x6fcc7ad4:
            # Use the native volcanic particle palette in the two rooms
            # with Uroktor, retaining the stage key and every other slot.
            f=Path('scratch/gu/nativeNX/arc/stage/m08d/m08d.arc')
            pec=next(c for _,k,c in arc(f.read_bytes()) if k==t)
            assert b[:12]==pec[:12] and b[:4]==b'PEC\\0' and len(b)==len(pec)==108
            b=bytearray(b)
            for a,source in [(7,7),(9,9)]:
                o=12+8*a
                b[o:o+8]=pec[12+8*source:20+8*source]
        if t==0x4c0db839:''',1)
f.write_text(s)
for name in ['release','publish']:
 f=d/(name+'.py');f.write_text(f.read_text().replace('CoastalVolcanoV2','CoastalVolcanoV3'))
