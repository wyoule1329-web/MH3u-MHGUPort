from arrange import *
GARM=(610,600,584,563,594)
def build(extra=None):
 b=bytearray(v9)
 def put(at,new,old=None):
  def enc(a):return asm(at,a) if isinstance(a,str)else a
  x=enc(new);y=enc(old)if old is not None else bytes(len(x))
  assert len(x)==len(y)and b[at+256:at+256+len(x)]==y,(hex(at),len(x),b[at+256:at+256+len(x)][:8].hex(),y[:8].hex())
  b[at+256:at+256+len(x)]=x
 # Retain DE's own ordered pass, duplicate detection, event and ownership guards.
 put(0x126b0,'b 0x1530dc','b 0x182600')
 put(0x183400,placement())
 put(0x1538f4,f'mov r1,#{len(seating())}','ldr r1,[r1]')
 for at,literal,r in [(0x1539a8,0x153ff0,'lr'),(0x153cc8,0x154048,'r3')]:
  put(at,f'add {r},pc,{r}',f'ldr {r},[pc,{r}]')
  put(literal,struct.pack('<I',0x183400-at-8),struct.pack('<I',0x23a818-at-8))
 # Marker 254 checks the local quest record directly. All DE entries keep the package test.
 put(0x153df0,'b 0x182a00','ldrb r0,[r3,#8]')
 put(0x182a00,'''ldrb r0,[r3,#8]
   cmp r0,#254
   bne 0x153df4
   ldr r7,[sp,#0x1c]
   b 0x153e80''')
 put(0x17a7a0,'pop {r4-r8,pc}','b 0x17c400')
 put(0x17c20c,'movweq r1,#11201','movweq r1,#11199')
 put(0x17c210,'b 0x182a20','b 0x17a104')
 put(0x182a20,'''beq 0x17a130
   b 0x17a104''')
 put(0x17ab00,'b 0x182a30','ldr r1,[r0]')
 put(0x182a30,'''ldr r1,[r0]
   cmp r1,#111
   bne 0x17ab04
   ldr r2,[r0,#16]
   cmp r2,#97
   bne 0x17ab04
   mov r1,#99
   str r1,[r0,#8]
   mov r0,#0
   bx lr''')
 for at,nxt,reg,temp,yes,loc in [(0x17f214,0x180700,'r2','r3',0x17f24c,0x182a60),(0x17f310,0x1807c0,'r1','r2',0x17f334,0x182a80)]:
  put(at,f'b {loc}',f'b {nxt}')
  put(loc,f'''movw {temp},#11197
    cmp r0,{temp}
    movweq {temp},#0x1022
    cmpeq {reg},{temp}
    beq {yes}
    b {nxt}''')
 # The two redundant create rows per part stay allocated for existing save data.
 put(0x14d2fc,'b 0x182aa0','push {r4-r11,lr}')
 put(0x182aa0,f'''push {{r0-r8,lr}}
   {relative('r7',0x182aa4,0x182b60)}
   ldr r1,[r0,#16]
   cmp r1,#0
   beq done
   ldrh r2,[r1,#92]
   sub r2,r2,#1
   cmp r2,#4
   bhi done
   ldrh r3,[r1,#98]
   cmp r3,#0
   beq done
   cmp r3,#1280
   bhi done
   add r7,r7,r2,lsl #1
   ldrh r7,[r7]
   add r4,r1,#204
   mov r5,r4
   mov r6,#0
  again:
   ldrh r8,[r4]
   sub r2,r8,r7
   cmp r2,#1
   bls skip
   strh r8,[r5]
   ldrh r8,[r4,#2]
   strh r8,[r5,#2]
   ldrh r8,[r4,#4]
   strh r8,[r5,#4]
   add r5,r5,#6
   add r6,r6,#1
  skip:
   add r4,r4,#6
   subs r3,r3,#1
   bne again
   strh r6,[r1,#98]
  done:
   pop {{r0-r8,lr}}
   push {{r4-r11,lr}}
   b 0x14d300''')
 put(0x182b60,struct.pack('<5H',*GARM))
 if extra:extra(put)
 for j in range(3):
  start,_,n=struct.unpack_from('<III',b,16+16*j);off=0xa0+j*32
  if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
 return bytes(b)
def cv():
 new={};rows=qq(11197)
 n,t,b=rows[1];w=qq(11276)[2][2]
 assert [(i,v,u) for i,(v,u) in enumerate(zip(b,w)) if v!=u]==[(74,11,34),(110,11,34)]
 rows[1]=n,t,w
 for i in range(8,len(rows)):
  n,t,b=rows[i];b=bytearray(b)
  if i==len(rows)-1:
   assert b[18]==11 and f.u(b,12)==11197
   b[18]=12;ext='.ext'
  else:
   ext='.gmd'
   for a,c in [('Ioprey','Wroggi'),('紅速龍','毒狗龍'),('红速龙','毒狗龙')]:b=b.replace(a.encode(),c.encode())
   assert b!=rows[i][2] and f.u(b,32)==len(b)-58
  new[NX+n+ext]=bytes(b)
  rows[i]=(n,t,bytes(b))
 new[NX+'loc/arc/quest/q0011197.arc']=pack(rows)
 return new
if __name__=='__main__':
 print(len(build()),len(cv()))
