from state import *
import sim as s
SWAPS[45].update({1048:SH,1051:CX})
def actorfile(h):return NX+f'arc/enemy/em{h:03}_12.arc'
def bonus6(host):
 b=next(b for n,t,b in arc((gu/'loc/arc/result.arc').read_bytes()) if n.endswith('/bui_s4'))
 record,=[b[i:i+462]for i in range(8,len(b),462) if f.h(b,i)==host]
 groups=[p for p in struct.iter_unpack('<BB',record[2:38]) if p[0]]
 out=bytearray(468);struct.pack_into('<H',out,4,host)
 off=38
 for i,(cond,count) in enumerate(groups):
  out[6+i]=cond;out[24+i]=count;total=0
  for _ in range(count):
   p,n,it=struct.unpack_from('<BBH',record,off);total+=p
   struct.pack_into('<BBH',out,off+4,p,n,SWAPS[host].get(it,it));off+=4
  assert total==100 and record[off:off+4]==b'\xff\0\0\0'
  out[off+4]=255;off+=4
 return bytes(out)
def limits(b,o):
 w=f.u(b,o);assert w&0xfff00000==0xe3000000 and 3274<=w&4095<=3276
 struct.pack_into('<I',b,o,w+8)
def ips6():
 b=bytearray(live(f.IPS));todo=f.BOUNDS.copy()
 note={0x5246bc,0x524750,0x55ff3c,0x55ff84,0x5b0cb8}
 i=5
 while i<len(b)-4:
  a,n=struct.unpack_from('>IH',b,i);a-=256
  if a in note:
   assert n==4 and b[i+6]==(160 if a==0x55ff3c else 161)
   b[i+6]+=2;note.remove(a)
  for k in list(todo):
   if a<=k and k+4<=a+n:limits(b,i+6+k-a);todo.remove(k)
  i+=6+n
 assert not todo and not note and i==len(b)-4
 return bytes(b)
def notes6():
 return journal.notes()[:-16]+b''.join(struct.pack('<IHBBHHBBBB',idx,0xc00+h,10 if h==45 else 11,6 if h==45 else 5,idx-34,65535,3,1,1,0) for m,h,idx,cell in FAMILIES.values())+journal.notes()[-16:]
def module6():
 b=bytearray(live(f.SUB))
 def put(at,new,old=None):
  def code(src):return asm(at,src)if isinstance(src,str)else src
  a=code(new);x=code(old)if old is not None else bytes(len(a))
  assert len(x)==len(a) and b[at+256:at+256+len(a)]==x,(hex(at),len(a),len(x),b[at+256:at+256+len(a)].hex()[:24],x.hex()[:24])
  b[at+256:at+256+len(a)]=a
 for a in (0x14448,0x144dc,0x14578):limits(b,256+a)
 for a,op in [(0xf2d8,'mov r0'),(0xf2f0,'mov r1'),(0xf310,'mov r1'),(0xf3e8,'cmp r2'),(0xf75c,'mov r2')]:
  put(a,f'{op},#{POOL}',f'{op},#0x180000')
 put(0x17a004,'mov r3,#34','mov r3,#32')
 put(0x17a07c,struct.pack('<2H',STEEL,GREEN))
 # Normalize only selector indices. The real IDs remain distinct in the manager.
 for j,(addr,r) in enumerate([(0x17ca0c,2),(0x17cb04,2),(0x17ca88,2),(0x17cb88,2),(0x17cbcc,3),(0x17cc10,1),(0x17cc48,2),(0x17cc88,2),(0x17cd0c,2),(0x17ce48,1),(0x17d078,2),(0x180374,1)]):
  at=0x180500+j*32;chk=f'cmp r{r},#{14 if j<2 else 13}'
  put(addr,f'b {at}',chk)
  body=f'cmp r{r},#30\nmoveq r{r},#5\n'
  if j<2:body+=f'cmp r{r},#31\nmoveq r{r},#14\n'
  put(at,body+chk+f'\nb {addr+4}')
 put(0x17f214,'b 0x180700','movw r3,#11276')
 put(0x180700,f"""
    movw r3,#{STEEL}
    cmp r0,r3
    cmpeq r2,#45
    beq swap
    movw r3,#{GREEN}
    cmp r0,r3
    cmpeq r2,#37
    movwne r3,#11276
    bne 0x17f218
 swap:
    bic r1,r1,#0xf00
    orr r1,r1,#0xc00
    str r1,[r4,#12]
    b 0x17a45c
 """)
 # Both Notes aliases and quest-local live actor names
 put(0x17fc00,'b 0x180780','ldrh r1,[r0,#4]')
 put(0x180780,'ldrh r1,[r0,#4]\n'+''.join(f'movw r3,#{0xc00+h}\ncmp r1,r3\nmovweq r2,#{idx}\nbeq 0x17fc48\n'for m,h,idx,cell in FAMILIES.values())+'b 0x17fc04')
 put(0x17f310,'b 0x1807c0','movw r2,#11276')
 put(0x1807c0,''.join(f'movw r2,#{q}\ncmp r0,r2\ncmpeq r1,#{h}\nmovweq r1,#{idx}\nbeq finish\n'for q,(m,h,idx,cell) in FAMILIES.items())+"""
   movw r2,#11276
   b 0x17f314
 finish:
   str r1,[r4]
   mov r0,#1
   pop {r4,pc}
 """)
 put(0x179a00,'b 0x180820','b 0x17f400')
 put(0x180820,f"""
    ldrh r1,[r0,#4]
    cmp r1,#45
    cmpne r1,#37
    bne 0x17f400
    ldr r2,[r0]
    cmp r2,#0
    beq 0x17f400
    ldr r2,[r2,#164]
    cmp r2,#0
    beq 0x17f400
    ldrb r2,[r2,#44]
    cmp r2,#4
    bne 0x17f400
    push {{r4,lr}}
    mov r4,r0
    bl 0x108c0
    ldrh r1,[r4,#4]
    cmp r1,#45
    movweq r2,#{STEEL}
    movwne r2,#{GREEN}
    cmp r0,r2
    mov r0,r4
    pop {{r4,lr}}
    bne 0x17f400
    cmp r1,#45
    beq 0x1808a0
    b 0x1808c0
 """)
 for at,key,h in [(0x1808a0,0x181000,45),(0x1808c0,0x181200,37)]:
  put(at,relative('r2',at,key)+'str r2,[r0]\nmov r0,#1\nbx lr');put(key,bonus6(h))
 put(0x17fa24,'mov r3,#32','mov r3,#24')
 put(0x17fa44,'cmp r3,#163','cmp r3,#161')
 put(0x17fbbc,'cmp r1,#163','cmp r1,#161')
 put(0x180100,notes6(),journal.notes()+bytes(32))
 put(0x17fcac,'b 0x180900','uxth r1,r1')
 put(0x180900,'uxth r1,r1\n'+''.join(f'movw r3,#{0xc00+h}\ncmp r1,r3\nmovweq r0,#{196+cell}\nbxeq lr\n'for m,h,idx,cell in FAMILIES.values())+'b 0x17fcb0')
 for i in range(5):
  loc=0x17fe00+128*i;dst=0x180940+64*i
  put(loc,f'b {dst}','ldrh r1,[r0,#4]')
  put(dst,'ldrh r1,[r0,#4]\n'+''.join(f'movw r3,#{0xc00+h}\ncmp r1,r3\nmoveq r1,#{h}\nstrheq r1,[r0,#4]\n'for m,h,idx,cell in FAMILIES.values())+f'b {loc+4}')
 put(0x180200,'b 0x180ac0','ldr r1,[r0,#12]')
 put(0x180ac0,f"""
    ldr r1,[r0,#12]
    cmp r1,#37
    cmpne r1,#32
    bne 0x180204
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
    movw r2,#{STEEL}
    cmp r0,r2
    cmpeq r1,#37
    moveq r1,#238
    movw r2,#{GREEN}
    cmp r0,r2
    cmpeq r1,#32
    moveq r1,#239
    str r1,[r4,#12]
    mov r0,r4
    pop {{r4,lr}}
    b 0x1c0e0
 """)
 for j in range(3):
  start,_,n=struct.unpack_from('<III',b,16+16*j);off=0xa0+j*32
  if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
 return bytes(b)
if __name__=='__main__':
 ips6();x=s.Sim(module6());print(x.table()[-4:])
