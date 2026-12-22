"""Scope all host substitutions to the two new quests."""
from quests import *
from runtime import relative,asm
GW=0x255
SM=0x1022
PL=47
def bonus(m):
    # Convert part break, capture and other groups to the live GU structure.
    out=bytearray(468)
    if m==45:
        raw=read('mhgu_de/great_baggi.bin');off=f.u(raw,36)
        assert raw[32:36]==b'BUI4'
        groups=list(zip(raw[off+8:off+11],raw[off+11:off+14]))
        src=raw[off+16:];key=GW
        items={3224:H,3225:B,3226:K,3227:F,458:453}
    else:
        b=next(d for n,t,d in arc((gu/'loc/arc/result.arc').read_bytes())if n.endswith('/bui_s4'))
        rec,=[b[o:o+462] for o in range(8,len(b),462) if f.h(b,o)==PL]
        groups=[p for p in struct.iter_unpack('<BB',rec[2:38]) if p[0]]
        src=rec[38:];items=LUD;key=PL
    struct.pack_into('<H',out,4,key)
    i=0
    for j,(cond,count) in enumerate(groups):
        out[6+j]=cond;out[24+j]=count
        total=0
        for _ in range(count):
            p,num,it=struct.unpack_from('<BBH',src,i)
            assert num and p
            struct.pack_into('<BBH',out,42+i,p,num,items.get(it,it))
            total+=p;i+=4
        assert total==100 and src[i:i+4]==b'\xff\0\0\0'
        out[42+i]=255;i+=4
    return bytes(out)
def module():
    b=bytearray(get(f.SUB))
    for address in (0x14448,0x144dc,0x14578):f.increase(b,256+address)
    def put(at,src,old=None):
        d=src if isinstance(src,bytes) else asm(at,src)
        prev=bytes(len(d)) if old is None else asm(at,old)
        assert len(d)==len(prev) and b[256+at:256+at+len(d)]==prev,(hex(at),len(d),len(prev))
        b[256+at:256+at+len(d)]=d
    put(0x17a004,'mov r3,#32','mov r3,#30')
    put(0x17a03c+60,struct.pack('<2H',HUNT,PEAK))
    put(0x17ca3e,struct.pack('<2H',11102,11201))
    put(0x17cb29,bytes([101,100]))
    for a in [0x17ca0c,0x17cb04]:put(a,'cmp r2,#14','cmp r2,#12')
    # Only the first quest runs on the aliased volcano. Use the same
    # controller owner as the installed Baggi quest but distinct quest ID.
    put(0x17cabe,struct.pack('<H',11156))
    for addr,reg in [(0x17ca88,2),(0x17cb88,2),(0x17cbcc,3),(0x17cc10,1),(0x17cc48,2),(0x17cc88,2),(0x17cd0c,2),(0x17ce48,1),(0x17d078,2)]:
        put(addr,f'cmp r{reg},#13',f'cmp r{reg},#12')
    assert sum(struct.unpack_from('<3I',b,52))==0x250000
    struct.pack_into('<I',b,60,f.u(b,60)+0x400)
    put(0x17ce64,relative('r2',0x17ce64,0x250000),relative('r2',0x17ce64,0x24fa00))
    put(0x17ed00,crater.controls(read,45))
    put(0x17f1a0,struct.pack('<16H',GW,85,*[v.mask(v.links(45).get(i,())) for i in range(14)]))
    put(0x17c900,'b 0x17f200','cmp r6,#48')
    put(0x17f200,f"""
        cmp r6,#48
        bne 0x17c93c
        bl 0x108c0
        ldr r1,[r4,#12]
        uxth r2,r1
        movw r3,#{HUNT}
        cmp r0,r3
        beq wroggi
        movw r3,#{PEAK}
        cmp r0,r3
        cmpeq r2,#47
        beq use
        b 0x17c908
    wroggi:
        movw r3,#{SM}
        cmp r2,r3
        cmpne r2,#85
        movw r3,#{GW}
        cmpne r2,r3
        bne 0x17c908
    use:
        bic r1,r1,#0xf00
        orr r1,r1,#0xd00
        str r1,[r4,#12]
        b 0x17a45c
    """)
    put(0x179000,'b 0x17f300','ldrh r1,[r0,#4]')
    put(0x17f300,f"""
        push {{r4,lr}}
        mov r4,r0
        bl 0x108c0
        ldrh r1,[r4,#4]
        movw r2,#{HUNT}
        cmp r0,r2
        beq gw
        movw r2,#{PEAK}
        cmp r0,r2
        cmpeq r1,#47
        movweq r1,#291
        beq use
        b prev
    gw:
        movw r2,#{SM}
        cmp r1,r2
        movweq r1,#290
        beq use
        movw r2,#{GW}
        cmp r1,r2
        cmpne r1,#85
        bne prev
        movw r1,#289
    use:
        str r1,[r4]
        mov r0,#1
        pop {{r4,pc}}
    prev:
        mov r0,r4
        pop {{r4,lr}}
        b 0x179004
    """)
    put(0x179a00,'b 0x17f400','ldrh r1,[r0,#4]')
    put(0x17f400,f"""
        ldrh r1,[r0,#4]
        movw r2,#{GW}
        cmp r1,r2
        cmpne r1,#85
        cmpne r1,#47
        bne 0x179a04
        ldr r2,[r0]
        cmp r2,#0
        beq 0x179a04
        ldr r2,[r2,#164]
        cmp r2,#0
        beq 0x179a04
        ldrb r2,[r2,#44]
        cmp r2,#4
        bne 0x179a04
        push {{r4,lr}}
        mov r4,r0
        bl 0x108c0
        ldrh r1,[r4,#4]
        cmp r1,#47
        movweq r2,#{PEAK}
        movwne r2,#{HUNT}
        cmp r0,r2
        mov r0,r4
        pop {{r4,lr}}
        bne 0x179a04
        cmp r1,#47
        beq 0x17f4b0
        b 0x17f490
    """)
    for at,key,m in [(0x17f490,0x17f600,45),(0x17f4b0,0x17f800,56)]:
        put(at,relative('r2',at,key)+'str r2,[r0]\nmov r0,#1\nbx lr')
        put(key,bonus(m))
    for j in range(3):
        start,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
    return bytes(b)
if __name__=='__main__':print(len(module()))
