"""Extend the installed v6.0.1 Notes arrays, without growing any save field."""
from venom import *
from PIL import Image
LIST=0x250500
ORDER=0x251000
SHIFT=0x2715000
# Notes ID, shared size owner, name index, class, stars, icon cell
NEW=[(0xd55,GW,289,4,3,38),(0xd2f,PL,291,8,4,39),(0x1d22,SM,290,4,1,40),(0xd25,37,288,11,7,41)]
# Exclude Apex variants and the two tail actors.
EXTRA=[(0x60d,13,'G Crimson Fatalis')]
def notes():
    return b''.join(struct.pack('<IHBBHHBBBB',name,mid,kind,stars,254+i,65535,*((2,0,0,0) if host==SM else (3,1,1,0))) for i,(mid,host,name,kind,stars,cell)in enumerate(NEW))+b''.join(
        struct.pack('<IHBBHHBBBB',292+i,mid,kind,7,258+i,65535,3,int(i>0),int(i>0),0)
        for i,(mid,kind,title) in enumerate(EXTRA))+bytes(4)+bytes([255])*4+bytes(8)
def regs():
    return ''.join(f'movw r3,#{mid}\ncmp r1,r3\nmovweq r1,#{host}\nstrheq r1,[r0,#4]\n'for mid,host,*_ in NEW)
def install(raw):
    b=bytearray(raw)
    assert sum(struct.unpack_from('<3I',b,52))==0x250400
    struct.pack_into('<I',b,60,f.u(b,60)+0x1c00)
    def put(at,code,old=None):
        block=asm(at,code) if isinstance(code,str) else code
        start=256+at
        pre=bytes(len(block)) if old==None else asm(at,old)
        assert pre==b[start:start+len(block)],(hex(at),len(block))
        b[start:start+len(block)]=block
    for lit,pc,start,new in [(0x1504f0,0x1502ec,0x2403c4,LIST),(0x1507ac,0x15056c,0x2403c4,LIST),(0x1504f8,0x1503f4,0x241274,ORDER),(0x1507b4,0x15063c,0x241274,ORDER),(0x1509b4,0x150998,0x241274,ORDER)]:
        assert f.u(b,lit+256)+pc==start
        struct.pack_into('<I',b,lit+256,new-pc)
    # Relocated GOT entry used to redirect GU's list pointer in module_init.
    off=0x1bd468-0x878
    assert f.u(b,off)==0x2403c4
    struct.pack_into('<I',b,off,LIST)
    put(0x1504e8,'b 0x17fa00','pop {r4,r5,r6,r7,r8,sl,fp,pc}')
    put(0x17fa00,relative('r0',0x17fa00,LIST+156*16)+relative('r1',0x17fa0c,0x180100)+relative('r2',0x17fa18,ORDER+156*4)+"""
        mov r3,#24
    addrow:
        ldr r4,[r1],#4
        str r4,[r0],#4
        subs r3,r3,#1
        bne addrow
        mov r3,#156
    addorder:
        str r3,[r2],#4
        add r3,r3,#1
        cmp r3,#161
        bne addorder
        pop {r4,r5,r6,r7,r8,sl,fp,pc}
    """)
    put(0x180100,notes())
    # List-only visibility. Do not touch the quest/talk unlock conditions
    # or the NEW-bit map. A DE package that failed to load stays hidden.
    put(0x186b4,'b 0x17fb60','b 0x15097c')
    put(0x17fb60,relative('r2',0x17fb60,ORDER)+relative('r3',0x17fb6c,LIST)+"""
        ldr r1,[r0,#20]
        ldr r1,[r2,r1,lsl #2]
        add r3,r3,r1,lsl #4
        ldrb r1,[r3,#6]
        cmp r1,#255
        mvnne r1,#0
        moveq r1,#0
        str r1,[r0]
        mov r0,#0
        bx lr
    """)
    put(0x18894,'b 0x17fbb0','b 0x150c94')
    put(0x17fbb0,"""
        ldr r1,[r0,#24]
        cmp r1,#156
        blo 0x150c94
        cmp r1,#161
        movlo r1,#1
        movhs r1,#0
        str r1,[r0]
        mov r0,#1
        bx lr
    """)
    put(0x179000,'b 0x17fc00','b 0x17f300')
    put(0x17fc00,'ldrh r1,[r0,#4]\n'+''.join(f'movw r3,#{mid}\ncmp r1,r3\nmovweq r2,#{name}\nbeq special\n'for mid,host,name,*_ in NEW)+"""
        b 0x17f300
    special:
        str r2,[r0]
        mov r0,#1
        bx lr
    """)
    # Reproduce GU's icon getter (the active DE reg_icon table, including
    # dynamic save-slot icon assignments), handle just the 4 Notes aliases first.
    put(0x17fcac,'uxth r1,r1\n'+''.join(f'movw r3,#{mid}\ncmp r1,r3\nmovweq r0,#{196+cell}\nbxeq lr\n'for mid,host,name,kind,stars,cell in NEW)+'b 0x17fd00')
    put(0x17fd00,relative('ip',0x17fd00,0x50b64-SHIFT)+"""
        push {r4,lr}
        mov r0,r1
        blx ip
    """+relative('r2',0x17fd18,0x1bce9c)+"""
        cmp r0,#181
        ldrlo r0,[r2,r0,lsl #2]
        movhs r0,#109
        pop {r4,pc}
    """)
    for i,(loc,target) in enumerate([(0xa34,0x1dda4),(0xa7c,0x1deb0),(0x95c,0x1db68),(0x9a4,0x1dc3c),(0x9ec,0x1dcf0)]):
        addr=0x17fe00+128*i
        put(loc,f'bl {addr}',f'bl {target}')
        put(addr,'ldrh r1,[r0,#4]\n'+regs()+f'b {target}')
    # GU's enemy panel calls the setter with the micon pair (2,7).
    # Change the saved r3 BEFORE DE binds the extra atlas, only when
    # both the host icon and the current quest match. No global alias.
    put(0x7ba4,'bl 0x180200','bl 0x1c0e0')
    put(0x180200,f"""
        ldr r1,[r0,#12]
        cmp r1,#228
        cmpne r1,#39
        bne 0x1c0e0
        ldr r2,[r0,#72]
        cmp r2,#0
        beq 0x1c0e0
        ldr r3,[r2]
        cmp r3,#2
        ldreq r3,[r2,#4]
        cmpeq r3,#7
        bne 0x1c0e0
        push {{r4,lr}}
        mov r4,r0
        bl 0x108c0
        ldr r1,[r4,#12]
        movw r2,#{HUNT}
        cmp r0,r2
        cmpeq r1,#228
        moveq r1,#{196+NEW[0][5]}
        movw r2,#{PEAK}
        cmp r0,r2
        cmpeq r1,#39
        moveq r1,#{196+NEW[1][5]}
        str r1,[r4,#12]
        mov r0,r4
        pop {{r4,lr}}
        b 0x1c0e0
    """)
    for j in range(3):
        start,_,n=struct.unpack_from('<III',b,16+16*j)
        off=0xa0+j*32
        if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
    return bytes(b)
def patches(raw):
    assert raw[:5]==b'IPS32' and raw[-4:]==b'EEOF'
    b=bytearray(raw[:-4]);i=5
    changes={0x5246bc,0x524750,0x55ff3c,0x55ff84,0x5b0cb8,0x5b0ce4}
    while i<len(b):
        addr,n=struct.unpack_from('>IH',b,i);addr-=256
        if addr in changes:
            assert n==4
            if addr==0x5b0ce4:
                assert f.u(b,i+6)+0x5b0ba0==SHIFT+0x241274
                struct.pack_into('<I',b,i+6,SHIFT+ORDER-0x5b0ba0)
            else:
                assert b[i+6]==156
                b[i+6]=160 if addr==0x55ff3c else 161
            changes.remove(addr)
        assert addr+n<=0x560ca4 or addr>=0x560cac
        i+=6+n
    assert not changes and i==len(b)
    jump=asm(0x560ca4,'add ip,pc,#0x2200000\nadd pc,ip,#0x134000')
    return bytes(b)+struct.pack('>IH',0x560da4,len(jump))+jump+b'EEOF'
def art():
    source=cafe_tex(next(b for n,t,b in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if 'td_icon_m' in n))
    assert source.shape==(1024,1024,4)
    for size in ['sd','hd']:
        path='mhgu_de/micon_'+size+'.tex'
        d=read(path);sheet=np.array(tex.decode(d));step=sheet.shape[0]//7
        step=72 if size=='sd' else 144
        for k,(_,_,_,_,_,cell) in zip([40,50,43,55],NEW):
            sx,sy=k%9*112,k//9*112
            a=source[sy:sy+112,sx:sx+112]
            dx,dy=cell%7*step,cell//7*step
            assert not sheet[dy:dy+step,dx:dx+step,3].any(),(size,cell)
            sheet[dy:dy+step,dx:dx+step]=np.asarray(Image.fromarray(a).resize((step,step),Image.Resampling.LANCZOS))
        out=encode(d,sheet)
        # Preserve every original BC3 block in untouched cells at level zero.
        w,h,bpp,bh,off,length=tex.gu_layout(len(sheet),len(sheet),1,'bc3')[0]
        assert len(out)==len(d)==length+24
        keep=tex.deswizzle(d[24:],w,h,bpp,bh)
        new=tex.deswizzle(out[24:],w,h,bpp,bh)
        for *_,cell in NEW:
            dx,dy=cell%7*step//4,cell//7*step//4
            keep[dy:dy+step//4,dx:dx+step//4]=new[dy:dy+step//4,dx:dx+step//4]
        yield NX+path,d[:24]+tex.swizzle(keep,bpp,bh)
