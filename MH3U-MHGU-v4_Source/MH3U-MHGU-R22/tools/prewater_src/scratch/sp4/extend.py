from pathlib import Path
f=Path('Sandy-Plains-v4/src/runtime.py')
s=f.read_text().replace('Q=11199','''Q=11199
HUNTS={11290:11201,11291:11405,11292:11405}
UNLOCK={Q:11102,**HUNTS}
BLACK=11292
SAND=0x24d400
# Keep quest IDs in the free group-11 range. Board rank comes from questData.
def match(reg,tmp):
    return '\\n'.join(f'movw {tmp},#{num}\\ncmp {reg},{tmp}\\nmovweq {reg},#{Q}' for num in HUNTS)+'\\n'
''')
s=s.replace('emit(0x17a000,f"""','emit(0x17a000,"".join(f"""').replace('movw r0,#{Q}','movw r0,#{qid}',1).replace('        ldr r0,[sp,#16]','    """ for qid in UNLOCK)+"""\n        ldr r0,[sp,#16]',1)
i=s.index('    # The vanilla');j=s.index('        ldr r3,[r3]',i)
s=s[:i]+'''    # Query a vanilla quest of the same star for availability.
    link(0x12cc,'bl 0x178200','bl 0x17a100')
    cases=''.join(f'movw r2,#{q}\\ncmp r1,r2\\nmovweq r1,#{ref}\\nbeq unlock\\n' for q,ref in UNLOCK.items())
    emit(0x17a100,'ldr r1,[r0,#8]\\n'+cases+"""
        b 0x178200
    unlock:
        push {r4,lr}
        ldr r4,[r0,#4]
    """+relative('r3',0x17a110+16*len(UNLOCK),0x1b1000)+"""
'''+s[j:]
s=s.replace('        movw r1,#11102\n','').replace('is isolated to Q','is isolated to these IDs')
s=s.replace('emit(0x17a200,f"""','emit(0x17a200,match("r0","r2")+f"""').replace('        ldr r7,[r1,#8]\n        movw r3','        ldr r7,[r1,#8]\n    """+match("r7","r3")+f"""\n        movw r3')
s=s.replace('        bl 0x108c0\n        movw r1,#{Q}','        bl 0x17a800\n        movw r1,#{Q}')
i=s.index('    for j in range(3):')
s=s[:i]+'''    emit(0x17a800,"push {r4,lr}\\nbl 0x108c0\\n"+match('r0','r1')+"pop {r4,pc}")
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
    select=''.join(f'movw r2,#{q}\\ncmp r4,r2\\nbeq local\\n' for q in UNLOCK)
    emit(0x17aa00,"cmp r0,#0\\nbeq done\\n"+select+"""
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
''' +s[i:]
assert 0x1b8ef0+0x94510==0x24d400
f.write_text(s)
f=f.with_name('check.py')
s=f.read_text().replace('from runtime import patch','from runtime import patch,HUNTS,UNLOCK,BLACK,SAND').replace('old+[(Q,65536)]','old+[(q,65536) for q in UNLOCK]').replace('(0,5,5,None)]:','(0,5,5,None)]+[(q,5,40,131) for q in HUNTS]:').replace('if q in (Q,11399):','if q in UNLOCK or q==11399:').replace('==(q==Q)','==(q in UNLOCK)')
s=s.replace('    # Check both','''    s.put(G+0x188ca48,ACT);s.put(ACT+0x48,5)
    for q in [11399,*UNLOCK,11399,BLACK,11399]:
        s.put(MGR+0xe0,q)
        ptr=s.call(0x10d38)
        assert ptr==M+(SAND if q in UNLOCK else 0x1b8ef0),(q,hex(ptr-M))
        assert s.u.mem_read(ptr+5,1)[0]==(40 if q in UNLOCK else 32)
        assert s.get(ptr+156)==61
        if q in UNLOCK:
            assert s.get(ptr+128)&65535==257
            assert int.from_bytes(s.u.mem_read(ptr+138,2),'little')&512
    s.put(ACT+0x48,3)
    assert not s.call(0x10d38)
    for q in [11378,BLACK,11291,11290]:
        s.put(MGR+0xe0,q)
        slot=s.call(0x10a48,TABLE)
        if q==11378:ref=slot,s.get(TABLE)
        if q==BLACK:assert (slot,s.get(TABLE))==ref and slot!=0xffffffff
        if q in (11290,11291):assert slot==0xffffffff
    print('Isolated Dunes / Sandy Plains stage masks and DE Black Diablos owner passed.')
    # Check both''')
s=s.replace('        s.put(R+8,Q);s.put(R+4,TABLE);s.put(TABLE,0)\n        assert s.call(0x17a100)==1 and s.get(TABLE)==val and s.get(TABLE+4)==11102','''        for q,ref in UNLOCK.items():
            s.put(R+8,q);s.put(R+4,TABLE);s.put(TABLE,0)
            assert s.call(0x17a100)==1 and s.get(TABLE)==val and s.get(TABLE+4)==ref''')
f.write_text(s)
