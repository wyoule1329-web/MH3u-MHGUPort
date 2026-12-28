from d7 import *
V1='23546e4c80a6422fb0581e6f098d856b723a91dc86d3d09aa888cabf0f35d5bc'
def regular():
 rows=[]
 for path in sorted(Path('scratch/sp5/gu/nativeNX/loc/arc/quest').glob('q00113*.arc')):
  data=list(arc(path.read_bytes()))[-1][2]
  q=f.u(data,12)
  assert q==int(path.stem[1:])
  if data[18]==13:rows.append(q)
 assert rows==[i for i in range(11301,11368) if i not in (11315,11341,11342)]
 assert not set(rows).intersection(q for q,n in s.Sim(raw).table())
 return rows
def main_call(n):
 return f'movw ip,#{n&65535}\nmovt ip,#{n>>16}\nadd ip,r5,ip\nblx ip\n'
def module7():
 assert sha256(raw).hexdigest()==V1
 b=bytearray(raw)
 def put(at,new,old=None):
  def code(src):return asm(at,src)if isinstance(src,str)else src
  a=code(new);x=code(old)if old is not None else bytes(len(a))
  assert a and len(x)==len(a) and b[at+256:at+256+len(a)]==x,(hex(at),len(a),len(x),b[at+256:at+256+len(a)].hex()[:24],x.hex()[:24])
  b[at+256:at+256+len(a)]=a
 # Only the target camera compares the ordinary zero-based sprite indices.
 for ia,ib,icon in [(0x180ac4,0x180b08,37),(0x180ac8,0x180b18,32)]:
  for at,op in ((ia,'cmp' if icon==37 else 'cmpne'),(ib,'cmpeq')):
   put(at,f'{op} r1,#{icon-1}',f'{op} r1,#{icon}')
 # Use stock quests verified as star 13. Never call back into custom IDs.
 rows=regular()
 put(0x181480,struct.pack('<65H',*rows,0))
 put(0x180504,'beq 0x181400','moveq r2,#5')
 put(0x181400,f"""
   push {{r4-r6,lr}}
   ldr r4,[r0,#4]
   {relative('r5',0x181408,0x181480)}
   {relative('r6',0x181414,0x1b1000)}
   ldr r6,[r6]
   movw ip,#0x2174
   movt ip,#0x3b
   add r6,r6,ip
 probe:
   mov r0,#0
   ldrh r1,[r5],#2
   cmp r1,#0
   beq writeback
   blx r6
   tst r0,#255
   beq probe
   mov r0,#1
 writeback:
   strb r0,[r4]
   mov r0,#1
   pop {{r4-r6,pc}}
 """)
 # Execute DE's placement first. Its hook is before GU's deduplicating
 # insertion. On 11303 only, ask GU to place Steel just ahead of it.
 put(0x126b0,'b 0x181540','b 0x1530dc')
 put(0x181540,f"""
   ldr r1,[r0,#4]
   movw r2,#11303
   cmp r1,r2
   bne 0x1530dc
   ldrb r1,[r0,#8]
   cmp r1,#13
   bne 0x1530dc
   ldr r1,[r0,#12]
   cmp r1,#0
   beq 0x1530dc
   push {{r4-r8,lr}}
   mov r4,r0
   bl 0x1530dc
   mov r6,r0
   cmp r0,#0
   bne finish
   ldr r7,[r4]
   cmp r7,#0
   beq finish
   {relative('r5',0x18158c,0x1b1000)}
   ldr r5,[r5]
   movw r8,#{STEEL}
   mov r0,r7
   mov r1,r8
   {main_call(0x3ba50c)}
   cmp r0,#0
   beq finish
   mov r1,#0
   {main_call(0x39b848)}
   cmp r0,#0
   beq finish
   ldr r1,[r0,#8]
   cmp r1,r8
   ldrbeq r1,[r0,#14]
   cmpeq r1,#13
   ldrbeq r1,[r0,#12]
   cmpeq r1,#0
   bne finish
   mov r3,r0
   mov r0,r7
   mov r1,r8
   mov r2,#13
   {main_call(0x3bb318)}
 finish:
   mov r0,r6
   pop {{r4-r8,pc}}
 """)
 for j in range(3):
  start,_,n=struct.unpack_from('<III',b,16+16*j);off=0xa0+j*32
  if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
 return bytes(b)
if __name__=='__main__':
 b=module7()
 print('changed bytes',sum(a!=c for a,c in zip(raw,b)))
