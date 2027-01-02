"""Gigginox v17. Solid skin and explicit intact/wound selection for quest 11162."""
from hashlib import sha256
from struct import pack_into as put, unpack_from as up
import xf
from arcpack import read,build
from arm import NS,assemble,digest
from upgrade16 import BOSS,GIGGI,QUEST,INPUTS as PREVIOUS

V16='3e06e5bbe4a5e4fee50713e9214893b446a8d9b31331601b26d15240eb1551ab'
INPUTS={NS:V16,QUEST:'4d416cb194f45f3e4a7f160cbd64fef94dbf10521de2caffcde6cf8a8b717767',
        BOSS:PREVIOUS[BOSS],GIGGI:PREVIOUS[GIGGI]}
VISIBLE=0x173800
GUARD=0x171c00
# Damage part, required flinches in this archive, intact group, damaged group.
PARTS=((6,2,1,3),(0,2,6,8),(7,2,11,13))
BASE_MAPS={0:'dark',1:'fracture',3:'calm'}

def opaque(tex):
    # This specific Switch TEX layout has an 0x40 header and 11 mip levels.
    # Tegra swizzling permutes entire BC3 blocks. Keep the eight color
    # bytes verbatim in every block, including the custom egg/gland UVs.
    assert len(tex)==1400384 and tex[:4]==b'TEX\0' and tex[8]==11 and tex[13]==23
    output=bytearray(tex)
    for j in range(8):
        output[64+j::16]=bytes([255 if j<2 else 0])*((len(tex)-64)//16)
    return bytes(output)

def boss(raw):
    assert digest(raw)==INPUTS[BOSS]
    ver,rows=read(raw)
    assert ver==17 and len(rows)==672
    assert [tuple(rows[656][2][a:a+4]) for a in (77,81,85)]==[(6,2,2,1),(0,2,2,2),(7,2,2,3)]
    def replace(i,data):
        rows[i]=(*rows[i][:2],bytes(data))
    mrl=bytearray(rows[5][2])
    for i,role in BASE_MAPS.items():
        path,kind,d=rows[i]
        p=up('<I',mrl,20)[0]+i*76+12
        assert mrl[p:p+64].rstrip(b'\0')==path.encode()
        path=path.split('_gg12')[0] if '_gg12' in path else path.removesuffix('_02_BM')
        path+='_gg17_'+role+'_BM'
        assert len(path)<64
        put('<64s',mrl,p,path.encode())
        rows[i]=(path,kind,opaque(d))
    replace(5,mrl)
    model=bytearray(rows[6][2])
    assert up('<4s5H',model)==(b'MOD\0',212,62,37,6,8846)
    # Model-space culling only. Leave the position reconstruction box,
    # mesh streams, collision data and game size untouched.
    put('<4f',model,64,0,0,0,2816.)
    base=up('<I',model,48)[0]
    removed=[]
    for j in range(37):
        p=base+48*j
        mode,n,desc,flags=up('<HHII',model,p)
        if not flags&1:continue
        gp,mat=desc&4095,(desc>>12)&4095
        if mat==2:
            assert (gp,mode)==(100,0xe4c0)
            model[p+8]&=0xfe
            removed.append(j)
        else:
            assert mode==0xefff and mat in (0,1,3)
    assert removed==[7,8,16,25,29]
    replace(6,model)
    d=rows[7][2]
    obj=xf.parse(d)
    states=obj['mPartsVisibleGroupList']['mpArray']
    first=states[0]['mPartsVisibleInfo']['mpArray']
    assert [(x['パーツ番号'],x['描画']) for x in first]==[(17,1),(100,1),(16,0)]
    first[1]['描画']=0
    for _,_,good,scar in PARTS:
        for slot,draw in [(good,1),(scar,0)]:
            first.append(dict(first[0],パーツ番号=slot,描画=draw))
    replace(7,xf.build(d,obj))
    return build(rows,9)

def guard():
    # Both v16 actor/quest-gated paths call this after the rage selector.
    # Never infer a wound from a transiently hidden mesh. The three u8
    # flinch counts live in 12-byte native per-part records, capped at 14.
    # Keep the fallback when the rage controller selects the second body.
    code='''
        push {r4,r5,r6,lr}
        mov r4,r0
        ldr r1,[r4,#0x110]
        tst r1,#1
        orrne r1,r1,#0x20000
        bicne r1,r1,#0x10000
        biceq r1,r1,#0x20000
        orreq r1,r1,#0x10000
        movw r3,#0x1428
        ldr r3,[r4,r3]
        cmp r3,#0
        beq done
    '''
    for part,count,normal,scar in PARTS:
        code+=f'''
        ldrb r2,[r3,#{0x3bc+12*part}]
        cmp r2,#14
        movhi r2,#0
        cmp r2,#{count}
        orrlo r1,r1,#{1<<normal}
        biclo r1,r1,#{1<<scar}
        bichs r1,r1,#{1<<normal}
        orrhs r1,r1,#{1<<scar}
        '''
    # CBMaterial's fourth float is fTransparency. Only touch the three
    # solid materials of this exact six-slot model. The alpha overlay,
    # effect actors and all UV / animation parameters remain separate.
    code+='''
        str r1,[r4,#0x110]
        ldr r3,[r3,#0x370]
        cmp r3,#0
        ble done
        ldr r2,[r4,#0xfc]
        cmp r2,#6
        bne done
        ldr r5,[r4,#0xf8]
        cmp r5,#0
        beq done
        mov r6,#4
    mat:
        ldr r2,[r5],#4
        cmp r6,#2
        beq advance
        cmp r2,#0
        beq advance
        ldr r3,[r2,#0x94]
        cmp r3,#1
        blo advance
        cmp r3,#32
        bhi advance
        ldr r2,[r2,#0x34]
        cmp r2,#0
        beq advance
        ldr r3,[r2,#24]
        lsr r3,r3,#20
        cmp r3,#0x214
        bne advance
        ldr r2,[r2,#28]
        bic r2,r2,#15
        cmp r2,#0x1000
        blo advance
        ldr r3,[r2,#12]
        mov r0,#0
        movt r0,#0x3f80
        cmp r3,r0
        strne r0,[r2,#12]
    advance:
        subs r6,r6,#1
        bne mat
    done:
        ldr r1,[r4,#0x110]
        pop {r4,r5,r6,pc}
    '''
    return assemble(GUARD,code)

def edits():
    code=guard()
    assert GUARD+len(code)<VISIBLE
    yield GUARD,bytes(len(code)),code
    yield VISIBLE,assemble(VISIBLE,'push {r4,r5,r6,lr}'),assemble(VISIBLE,f'b #{GUARD}')
    # Skip v16's duplicate early inference. The guard already wrote the mask.
    p=0x175b84
    yield p,assemble(p,'b #0x175b8c'),assemble(p,'b #0x175bb4')

def module(raw):
    assert digest(raw)==V16 and up('<3I',raw,16)==(256,0,0x184000)
    out=bytearray(raw)
    for p,old,new in edits():
        a=256+p
        assert len(new)==len(old) and out[a:a+len(old)]==old,hex(p)
        out[a:a+len(old)]=new
    out[160:192]=sha256(out[256:256+0x184000]).digest()
    return bytes(out)

def upgrade(data):
    for key,expected in INPUTS.items():
        if digest(data[key])!=expected:raise ValueError(f'Wrong v16 input for {key}')
    return {NS:module(data[NS]),BOSS:boss(data[BOSS])}
