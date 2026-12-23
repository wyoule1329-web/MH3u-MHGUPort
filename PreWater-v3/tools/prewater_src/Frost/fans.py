from common import *

RAM=0x250440
FAMILY=0x1763448
V00=0x17554e8
V01=0x17556a0
# The five empty rows of GU's 24-slot table already have copies of the
# other quills' effect, damage and sound references in the Lucent update.
NEW={12:3,13:4,8:1,14:6,15:7}
def feathers():
 rows=actor(MON)
 src={n:b for n,t,b in rows if n.startswith('shell/em/em037_02_shell00')and '_sh0' in n[-6:]}
 out=[];stem=family(0)
 for n,t,b in rows:
  if n==stem and t==DEF:
   ids=list(re.finditer(rb'em037_02_00_sh(\d{3})',b));assert len(ids)==24
   z=bytearray(b)
   for kind,donor in NEW.items():
    m=ids[kind];assert int(m[1])==donor
    name=stem+'_sh%03d'%kind
    z[m.start(1):m.end(1)]=('%03d'%kind).encode()
    rec=bytearray(src[stem+'_sh%03d'%donor])
    assert len(rec)==124 and struct.unpack_from('<4I',rec,8)==(8,9,3,143)
    # The unmodified profiles point along the actor's forward axis.
    # The new fallback fan is centered on its tail, with a downward slope.
    yaw=struct.unpack_from('<f',rec,56)[0]
    struct.pack_into('<ff',rec,52,6.,(yaw+360)%360-180.)
    struct.pack_into('<3f',rec,88,0.,-28.,0.)
    assert name not in src
    out.append((name,0x496f8f22,bytes(rec)))
   b=bytes(z)
  out.append((n,t,b))
 assert len(out)==len(rows)+5
 raw=pack(out);check=list(arc(raw));assert check==out
 ids=re.findall(rb'em037_02_00_sh(\d{3})',next(b for n,t,b in out if n==stem and t==DEF))
 assert list(map(int,ids))==list(range(24))
 assert all(sum(n==stem+'_sh%03d'%i and t==0x496f8f22 for n,t,b in out)==1 for i in range(24))
 print('All 24 Lucent quill profiles resolve, including 5 aiming profiles. The existing 19 profiles are unchanged.')
 return raw

def f32(v):return struct.unpack('<I',struct.pack('<f',v))[0]
def module():
 before=last(CORE);b=bytearray(before)
 assert hashlib.sha256(before).hexdigest()=='2a7b9864fb4a821ea4d9432ba6975bfc1c5b088d5a520849b0a64a1e81fd8848'
 def put(at,src,old=None):
  code=asm(at,src);a=at+256
  prev=asm(at,old) if old else bytes(len(code))
  assert len(prev)==len(code) and b[a:a+len(code)]==prev,hex(at)
  b[a:a+len(code)]=code
  return at+len(code)
 # Route through the previous update's guarded caller. Action step 2 is
 # the release clip of the slam, distinct from the windup that also has a frame 9.
 put(0x179108,'b 0x176000','b 0x178e40')
 end=put(0x176000,f"""
 cmp r8,#7
 bne done
 ldr r0,[r4,#0x500]
 ldrb r3,[r7,#0x1a1]
 mov r2,#3
 mov ip,r10
 cmp r9,#1
 beq sweep
 cmp r9,#8
 cmpne r9,#9
 cmpne r9,#115
 cmpne r9,#116
 beq burst
 cmp r9,#119
 blo charged
 cmp r9,#126
 bhi done
 burst:
 cmp r3,#2
 bne done
 {imm('r1',f32(54))}
 cmp r0,r1
 blo done
 {imm('r1',f32(68))}
 b range_end
 sweep:
 {imm('r1',f32(73))}
 cmp r0,r1
 blo done
 {imm('r1',f32(90))}
 b range_end
 charged:
 ldr r1,[r5,#8]
 cmp r1,#0
 beq done
 cmp r9,#108
 cmpne r9,#111
 beq slam
 cmp r9,#112
 bne double
 cmp r3,#3
 bne slam
 orr ip,ip,#0x40000000
 b spin
 double:
 cmp r9,#113
 bne single
 cmp r3,#1
 blo done
 cmp r3,#2
 bhi done
 orreq ip,ip,#0x40000000
 b spin
 single:
 cmp r9,#109
 cmpne r9,#110
 bne done
 spin:
 mov r2,#0
 {imm('r1',f32(94))}
 cmp r0,r1
 blo done
 {imm('r1',f32(119))}
 b range_end
 slam:
 cmp r3,#2
 bne done
 {imm('r1',f32(9))}
 cmp r0,r1
 blo done
 {imm('r1',f32(22))}
 range_end:
 cmp r0,r1
 bhs done
 ldr r0,[r5,#20]
 cmp r0,r10
 beq done
 ldr r0,[r5,#24]
 cmp r0,ip
 beq done
 str ip,[r5,#24]
 bl 0x180b60
 mov r0,#0
 str r0,[r5,#20]
 done:
 pop {{r4-r6,lr}}
 b 0x17910c
 """)
 assert end<=0x176200
 # Store the concrete param for validation on the return from GU. The fan
 # uses 12/13/8/14/15 in the existing row, never an out-of-range kind.
 put(0x180c9c,'bl 0x176200','str r8,[r1,#8]')
 end=put(0x176200,"""
 cmp r8,#3
 addlo r2,r8,#13
 addhs r2,r8,#9
 cmp r8,#1
 cmpne r8,#5
 moveq r2,#8
 cmp r8,#2
 moveq r2,#14
 cmp r8,#6
 movhs r2,r8
 addhs r2,r2,#8
 str r2,[r1,#8]
 bx lr
 """)
 assert end<0x176250
 put(0x180d44,'bl 0x176250','mov r0,r10')
 put(0x176250,"""
 str r1,[sp,#56]
 mov r0,r10
 bx lr
 """)
 put(0x180d60,'bl 0x176280','add r8,r8,#1')
 # After the GU request, only touch a live shell whose param is precisely
 # the one just submitted and whose owner is still Lucent. Never rotate
 # the enemy itself. The outer caller saves r4-r11. Keep its registers.
 end=put(0x176280,f"""
 ldr r1,[sp,#56]
 cmp r0,r1
 beq advance
 cmp r0,#0x10000
 blo advance
 cmn r0,#0x10000
 bhs advance
 tst r0,#3
 bne advance
 ldr r2,[r0,#12]
 and r2,r2,#7
 sub r2,r2,#1
 cmp r2,#1
 bhi advance
 movw ip,#0x136c
 ldr r2,[r0,ip]
 cmp r2,r1
 bne advance
 ldr r2,[r1,#12]
 cmp r2,r4
 bne advance
 push {{r4-r11,ip,lr}}
 mov r5,r0
 sub sp,sp,#16
 mov r0,r4
 mov r1,#143
 mov r2,sp
 {imm('ip',0xc1708)}
 add ip,r6,ip
 blx ip
 vldr s0,[sp]
 vldr s1,[sp,#8]
 vldr s2,[r7,#64]
 vldr s3,[r7,#72]
 vsub.f32 s0,s0,s2
 vsub.f32 s1,s1,s3
 vmul.f32 s4,s0,s0
 vmla.f32 s4,s1,s1
 vmov r0,s4
 {imm('r1',f32(2400.0**2))}
 cmp r0,r1
 bhi leave
 {imm('r1',f32(96.0**2))}
 cmp r0,r1
 blo rear
 {imm('ip',0x13efd70)}
 add ip,r6,ip
 blx ip
 {imm('r2',f32(65536/(2*math.pi)))}
 vmov s1,r2
 vmul.f32 s0,s0,s1
 vcvt.s32.f32 s0,s0
 vmov r0,s0
 b angle
 rear:
 ldr r0,[r7,#84]
 add r0,r0,#0x8000
 angle:
 cmp r8,#3
 sublo r1,r8,#1
 subhs r1,r8,#5
 movw r2,#3641
 mla r0,r1,r2,r0
 uxth r0,r0
 str r0,[r5,#0xfec]
 mov r0,#0
 str r0,[r5,#0xff0]
 vldr s0,[sp,#4]
 vldr s1,[r7,#68]
 vsub.f32 s2,s0,s1
 vmov r0,s2
 bic r0,r0,#0x80000000
 {imm('r1',f32(2400))}
 cmp r0,r1
 bhi leave
 {imm('r1',f32(90))}
 vmov s3,r1
 {imm('r1',f32(165))}
 vmov s4,r1
 vcmp.f32 s2,s3
 vmrs APSR_nzcv,fpscr
 vmovlt.f32 s2,s3
 vcmp.f32 s2,s4
 vmrs APSR_nzcv,fpscr
 vmovgt.f32 s2,s4
 vadd.f32 s0,s1,s2
 vstr s0,[r5,#68]
 vmov.f32 s0,#9.0
 vmul.f32 s0,s0,s2
 {imm('r1',f32(495))}
 vmov s1,r1
 vsub.f32 s0,s0,s1
 vcvt.s32.f32 s0,s0
 vmov r0,s0
 str r0,[r5,#0xfe8]
 leave:
 add sp,sp,#16
 pop {{r4-r11,ip,lr}}
 advance:
 add r8,r8,#1
 bx lr
 """)
 assert end<0x176600
 for j in range(3):
  start,va,n=struct.unpack_from('<III',b,16+j*16)
  p=160+j*32
  if any(b[p:p+32]):
   assert before[p:p+32]==hashlib.sha256(before[start:start+n]).digest()
   b[p:p+32]=hashlib.sha256(b[start:start+n]).digest()
 return bytes(b)
if __name__=='__main__':print(len(module()),len(feathers()))
