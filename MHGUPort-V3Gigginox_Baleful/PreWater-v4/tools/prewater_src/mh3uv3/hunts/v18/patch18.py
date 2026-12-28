"""Build the MHGU 1.4 v18 hunt changes from the merged v17 mod."""
from pathlib import Path
from struct import unpack_from as u, pack, pack_into
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse, zlib
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

NS='exefs/subsdk1'
ROOT='romfs/nativeNX/'
EXT=ROOT+'loc/quest/questData/questData_0011299.ext'
ARC=ROOT+'loc/arc/quest/q0011299.arc'
PATCH='Hunts-v17-to-v18.zip'
BEFORE={NS:'fa910cf67c33aca562487e99add90269a583a4225320b3b4ebaedb8db87e63d2',
        EXT:'5e689aad93ea262d6bf5a4ffe3b6c873a8325de95f2c4fbaf3429a9d87bcd231',
        ARC:'cb9da9712e05b18c0f5edf32ece7f8daf3aea0934f0942f783344989d3377f03'}
TUNDRA=(11156,11157,11158,11159,11162,11163,11198,11295,11296,11297,11298)
GSTATE=0x2504c0
asm=Ks(KS_ARCH_ARM, KS_MODE_ARM)
def digest(data):
    return sha256(data).hexdigest()
def encode(pc,s):
    return bytes(asm.asm(s,pc)[0])
def relative(pc,ptr,reg):
    delta=(ptr-pc-16)&0xffffffff
    return f'movw {reg},#{delta&65535};movt {reg},#{delta>>16};add {reg},pc,{reg}'
def check_nso(d):
    assert len(d)==2334664 and d[:4]==b'NSO0'
    for j in range(3):
        offset,va,n=u('<III',d,16+16*j)
        assert sha256(d[offset:offset+n]).digest()==d[160+j*32:192+j*32]

def runtime(d):
    check_nso(d)
    assert digest(d)==BEFORE[NS]
    b=bytearray(d)
    def write(pc,src,prev=None,limit=None):
        off=pc+256
        data=encode(pc,src)
        if limit is not None:
            assert pc+len(data)<=limit,(hex(pc),len(data),limit-pc)
        if prev!='body':
            old=encode(pc,prev) if prev else bytes(len(data))
            assert len(old)==len(data) and b[off:off+len(data)]==old,hex(pc)
        b[off:off+len(data)]=data
    # Position White Squall after the ordinary G3 Lagiacrus hunt.
    assert u('<III',d,256+0x183cc4)==(11299,11436,43)
    pack_into('<I',b,256+0x183cc8,11307)
    # The small monster's registry id stays 102c. Only its resource
    # request uses variant 12. Keep the upper request flags and the
    # unrelated Wroggi, boss and other stage paths.
    # Member test returns Z and modifies r3 only.
    write(0x17ae90, '\n'.join(f'movw r3,#{q};cmp r0,r3;bxeq lr' for q in TUNDRA)+'\nbx lr',limit=0x17af20)
    write(0x1767a0, """
        movw r3,#0x102c
        cmp r2,r3
        bne #0x176d00
        bl #0x17ae90
        beq #0x180724
        b #0x176d00
    """,'body',0x1767b8)
    # Existing name lookup has saved LR and r0..r2.
    write(0x1767d0,'bne #0x17af20','bne #0x1767f0')
    write(0x17af20, """
        movw r2,#0x1c2c
        cmp r1,r2
        beq #0x1767d4
        b #0x1767f0
    """,limit=0x17af40)
    write(0x1767d8,'bl #0x17ae90; nop','movw r2,#11162;cmp r0,r2')
    # Keep the old reserve controller and its bounded area table exclusive
    # to 11162. Ordinary Tundra actors can also spawn in area 8.
    write(0x17adc4,'bl #0x173280','bl #0x108c0')
    write(0x17add0,'bne #0x17af40','bne #0x178d80')
    write(0x17af40, """
        bl #0x17ae90
        bne #0x178d80
        mov r0,r4
        movw r2,#0x1054
        ldrb r3,[r0,r2]
        cmp r3,#1
        blo #0x178d80
        cmp r3,#9
        bhi #0x178d80
        bl #0x17ae34
        b #0x178d80
    """,limit=0x17af80)

    # Only reached for Green 11294, a matching live actor and record.
    # Use bank/clip from curMotion rather than inferring a motion from
    # action 7/1. Release cues in the supplied em037_00 motion events:
    # 2008 @42 and 2022 @175, request 50 on joint 142. 2021 @117
    # uses joint 143 during a rear slam and is deliberately excluded.
    # A short window handles stepped frames and temporarily full pools.
    # State +8 is a bitset of successfully posted rays; +12 is the
    # current release, +20 the first ray, +24 the synchronous owner.
    write(0x176e6c,f"""
        {relative(0x176e6c,0x1b1000,'r3')}
        ldr r3,[r3]
        movw ip,#0xa00
        movt ip,#0xb
        add ip,ip,r3
        mov r0,r4
        blx ip
        uxth r0,r0
        movw r1,#0x208
        cmp r0,r1
        moveq r2,#42
        beq time
        movw r1,#0x216
        cmp r0,r1
        bne reset
        mov r2,#175
    time:
        ldr r3,[r4,#0x500]
        vmov s0,r2
        vcvt.f32.u32 s0,s0
        vmov r1,s0
        cmp r3,r1
        blo reset
        add r2,r2,#8
        vmov s0,r2
        vcvt.f32.u32 s0,s0
        vmov r1,s0
        cmp r3,r1
        bhs reset
        ldr r1,[r6,#12]
        cmp r0,r1
        beq retry
        str r0,[r6,#12]
        mov r1,#0
        str r1,[r6,#8]
        b #0x177800
    retry:
        b #0x177c00
    reset:
        mov r1,#0
        str r1,[r6,#12]
        str r1,[r6,#8]
        b #0x178d80
    """,'body',0x176f20)
    # Select the stock forward 0..2 or 3..7 set once per motion.
    # Do not run the rear volley's yaw or low height correction.
    write(0x177810,'str r2,[r6,#20]; b #0x177c18',
          'str r4,[r6,#24]; b #0x177900')
    write(0x177c00,"""
        ldr r2,[r6,#20]
        ldr r1,[r6,#8]
        cmp r1,#7
        cmpne r1,#248
        beq #0x178d80
        nop
        str r4,[r6,#24]
        bl #0x180b60
        b #0x177818
    """,limit=0x177c40)
    # Reuse existing Green-only adapters. All other owners, including
    # Lucent, retain the 2d trajectory and slot translation.
    write(0x180c9c,'bl #0x177840','bl #0x176200')
    write(0x180d60,'bl #0x177880','bl #0x176280')
    write(0x180c64,'b #0x177c40','mov r0,r11')
    write(0x177c40,f"""
        {relative(0x177c40,GSTATE,'r2')}
        ldr r1,[r2,#24]
        cmp r1,r4
        bne allocate
        ldr r1,[r2,#8]
        mov r0,#1
        tst r1,r0,lsl r8
        addne r8,r8,#1
        bne #0x180d64
    allocate:
        mov r0,r11
        b #0x180c68
    """,limit=0x177c80)
    write(0x177898,'b #0x177c80','add r8,r8,#1')
    write(0x177c80,f"""
        {relative(0x177c80,GSTATE,'r2')}
        cmp r0,#0
        beq finish
        ldr r1,[r2,#8]
        mov r3,#1
        orr r1,r1,r3,lsl r8
        str r1,[r2,#8]
    finish:
        add r8,r8,#1
        bx lr
    """,limit=0x177cc0)
    # The caller has matched quest 11294, host 37, private family 00
    # and kind <24. Accept that owner's timed fan only. For stray
    # native requests use GU's existing invalid-row exit (id >= 412)
    # AFTER the mod's sentinel repair, bypassing the private lookup.
    # The engine then takes its normal failed-request cleanup. Never
    # modify shared definitions, family 01 or another actor's state.
    write(0x176fe8, """
        ldr r0,[r1,#24]
        cmp r0,r4
        bxeq lr
        mov r0,#412
        str r0,[r10,#4]
        b #0x181bfc
    """,'body',0x177008)
    b[160:192]=sha256(b[256:0x184100]).digest()
    check_nso(b)
    return bytes(b)

def ivory(header,archive):
    assert len(header)==369 and u('<I',header,12)==(11299,) and header[18]==14
    assert u('<4sHH',archive)==(b'ARC\0',17,19)
    p=12+80*18
    name,t,cs,flags,off=u('<64sIIII',archive,p)
    assert name.rstrip(b'\0')==EXT[len(ROOT):-4].replace('/','\\').encode()
    assert flags & 0x1fffffff==len(header) and off+cs==len(archive)
    assert zlib.decompress(archive[off:])==header
    updated=header[:18]+bytes([13])+header[19:]
    blob=zlib.compress(updated,9)
    result=bytearray(archive[:off])
    pack_into('<I',result,p+68,len(blob))
    return updated,bytes(result)+blob

def make(root):
    files={k:(root/k).read_bytes() for k in BEFORE}
    for k,h in BEFORE.items():
        if digest(files[k])!=h: raise ValueError('Expected the merged v17 copy of '+k)
    h,a=ivory(files[EXT],files[ARC])
    return {NS:runtime(files[NS]),EXT:h,ARC:a}

def writezip(path,files):
    with ZipFile(path,'x') as z:
        for k,data in files.items():
            zi=ZipInfo(k,(2026,1,1,0,0,0))
            zi.external_attr=0o100644<<16
            z.writestr(zi,data,ZIP_DEFLATED,compresslevel=9)
    with ZipFile(path) as z:
        assert not z.testzip() and z.namelist()==list(files)
        assert all(z.read(k)==v for k,v in files.items())

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O for validation')
    parser=argparse.ArgumentParser()
    parser.add_argument('merged',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    result=make(args.merged)
    writezip(args.output/PATCH,result)
    for k,d in result.items():print(digest(d),k)
