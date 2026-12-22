from actors9 import *
import runtime6,runtime8,fix7
KIND={**KIND,(55,1):2,(42,0):1,(42,1):1}
HOSTS={**HOSTS,55:RUST,42:SAND}
FAMS={**FAMS,55:[1],42:[0,1]}

# GUI list allocation reserved 0x250400..0x2504ff as alignment before
# LIST in journal.install. Use distinct offsets from the volcano context.
RAM=0x250440
ROWS=0x181d80
SHT=0x1763448
FID=0x15a0ce0
MGR=0x1892550
FAMS8=[(h,k)for h in HOSTS for k in FAMS[h]]
def load(r,a):return f'movw {r},#{a&65535}\nmovt {r},#{a>>16}\n'
def reload9():
 assert sha256(v2).hexdigest()=='07bb3bb3188d75eb0a759452558fb56e2eff6c5163a5edb8080bbba1742eed5f'
 buf=bytearray(v2)
 def put(loc,code,old=None):
  start=loc+256
  text=asm(loc,code) if isinstance(code,str) else code
  src=asm(loc,old) if old else bytes(len(text))
  assert text and len(src)==len(text) and buf[start:start+len(src)]==src,(hex(loc),len(text))
  buf[start:start+len(text)]=text
 put(0x181f00,"""cmp r5,#45
    movweq r1,#11293
    bxeq lr
    cmp r5,#37
    movweq r1,#11294
    bxeq lr
    cmp r5,#55
    movweq r1,#11251
    movwne r1,#11252
    bx lr""")
 # Dynamic row binding. Read the game's existing shell table and file hashes,
 # never infer a family ID from the monster number. Store row+1 only (no game
 # resource pointers). r4 monster, r5 host, r6 main, r7 storage, r8 metadata.
 put(ROWS,b''.join(struct.pack('<4I',h,*crc(h,k),KIND[h,k])for h,k in FAMS8))
 put(0x181800,f"""
    push {{r4-r11,ip,lr}}
    {relative('r6',0x181804,0x1b1000)}
    ldr r6,[r6]
    {relative('r7',0x181814,RAM)}
    {relative('r8',0x181820,ROWS)}
    ldr r0,[r7,#32]
    cmp r0,#1
    beq scanned
    {load('r4',SHT)}
    add r4,r4,r6
    {load('r5',FID)}
    add r5,r5,r6
    {load('r9',DEF)}
    movw r10,#0x6d0
    movt r10,#1
    mov r11,#0
    mov ip,#0
 scan:
    ldr r0,[r4,#8]
    add r4,r4,#12
    add r11,r11,#1
    cmp r0,#0
    beq step
    cmp r0,r10
    bhi step
    add r0,r5,r0,lsl #3
    ldr r1,[r0,#4]
    cmp r1,r9
    bne step
    ldr r1,[r0]
    mov r2,#0
 inner:
    add r3,r8,r2,lsl #4
    ldr r3,[r3,#4]
    cmp r3,r1
    streq r11,[r7,r2,lsl #2]
    addeq ip,ip,#1
    beq step
    add r2,r2,#1
    cmp r2,#8
    blo inner
 step:
    cmp r11,#412
    blo scan
    cmp ip,#8
    moveq ip,#1
    movne ip,#2
    str ip,[r7,#32]
 scanned:
    pop {{r4-r11,ip,pc}}
 """)
 # Preload missing native families through GU's standard registration routine.
 # Only run for a live large monster on its own quest. Never evict GU's cache.
 put(0x7d3c,'bl 0x181700','bl 0x178a00')
 put(0x181700,f"""
    ldr r1,[r0]
    cmp r1,#0
    beq 0x178a00
    movw r2,#0xb5f0
    ldrh r2,[r1,r2]
    cmp r2,#45
    cmpne r2,#37
    cmpne r2,#55
    cmpne r2,#42
    bne 0x178a00
    push {{r4-r11,ip,lr}}
    mov r11,r0
    mov r4,r1
    mov r5,r2
    bl 0x181910
    cmp r0,#0
    beq done
    movw r0,#0x1428
    ldr r1,[r4,r0]
    cmp r1,#0
    ldrne r2,[r1,#0x370]
    cmpne r2,#0
    ble done
    bl 0x181980
 done:
    mov r0,r11
    pop {{r4-r11,ip,lr}}
    b 0x178a00
 """)
 put(0x181910,f"""
    push {{r4,lr}}
    bl 0x108c0
    bl 0x181f00
    nop
    nop
    cmp r0,r1
    movne r0,#0
    popne {{r4,pc}}
    bl 0x181800
    {relative('r6',0x181934,0x1b1000)}
    ldr r6,[r6]
    {relative('r7',0x181944,RAM)}
    {relative('r8',0x181950,ROWS)}
    ldr r0,[r7,#32]
    cmp r0,#1
    movne r0,#0
    pop {{r4,pc}}
 """)
 put(0x181980,f"""
    push {{r4-r11,ip,lr}}
    {load('r9',MGR)}
    ldr r9,[r6,r9]
    cmp r9,#0
    beq done
    mov r10,#0
 each:
    add r0,r8,r10,lsl #4
    ldr r0,[r0]
    cmp r0,r5
    bne next
    ldr r11,[r7,r10,lsl #2]
    subs r11,r11,#1
    cmp r11,#412
    bhs next
    add r0,r9,r11,lsl #2
    ldr r0,[r0,#0x1c]
    cmp r0,#0
    bne next
    ldr r0,[r7,#44]
    cmp r0,r4
    ldreq r0,[r7,#48]
    cmpeq r0,r9
    bne new
    ldr r0,[r7,#52]
    mov r1,#1
    tst r0,r1,lsl r10
    bne next
    b prereq
 new:
    str r4,[r7,#44]
    str r9,[r7,#48]
    mov r0,#0
    str r0,[r7,#52]
 prereq:
    add r0,r11,r11,lsl #1
    {load('r1',SHT+8)}
    add r1,r6,r1
    ldr r1,[r1,r0,lsl #2]
    mov r0,#0
    {load('ip',0x152960)}
    add ip,r6,ip
    blx ip
    cmp r0,#0
    beq next
    ldr r0,[r7,#52]
    mov r1,#1
    orr r0,r0,r1,lsl r10
    str r0,[r7,#52]
    mov r0,r9
    mov r1,r4
    mov r2,r11
    {load('ip',0x48c388)}
    add ip,r6,ip
    blx ip
 next:
    add r10,r10,#1
    cmp r10,#8
    blo each
 done:
    pop {{r4-r11,ip,pc}}
 """)
 # DE has already checked ownership against the ten enemy slots at 2c960.
 # Use DE's original mark/lookup/cleanup for all other monsters.
 put(0x2c960,'b 0x181b00','ldrh r0,[sb,r0]')
 put(0x181b00,f"""
    ldrh r0,[sb,r0]
    cmp r0,#37
    cmpne r0,#45
    cmpne r0,#55
    cmpne r0,#42
    bne 0x2c964
    push {{r4-r11,ip,lr}}
    mov r5,r0
    mov r4,r9
    mov r10,r8
    bl 0x181910
    cmp r0,#0
    beq finish
    {load('r9',MGR)}
    ldr r9,[r6,r9]
    cmp r9,#0
    beq finish
    ldr r11,[r10,#4]
    cmp r11,#412
    blo valid
    movw r1,#413
    cmp r11,r1
    cmnne r11,#1
    bne finish
    bl 0x181e00
    cmp r0,#412
    bhs finish
    mov r11,r0
 valid:
    add r0,r11,#1
    mov r1,#0
 look:
    add r3,r8,r1,lsl #4
    ldr r2,[r7,r1,lsl #2]
    cmp r2,r0
    beq found
    add r1,r1,#1
    cmp r1,#8
    blo look
    b finish
 found:
    ldr r0,[r3]
    cmp r0,r5
    bne finish
    ldr r0,[r10,#8]
    ldr r1,[r3,#12]
    cmp r0,r1
    bhs finish
    ldr r2,[r3,#8]
    {load('r0',0x2126a64)}
    ldr r0,[r6,r0]
    cmp r0,#0
    beq finish
    ldr r1,[r0]
    ldr r1,[r1,#0x38]
    {load('r3',DEF)}
    blx r1
    cmp r0,#0
    beq finish
    str r11,[r10,#4]
    add r1,r9,r11,lsl #2
    str r0,[r7,#40]
    str r1,[r7,#36]
 finish:
    mov r0,r5
    pop {{r4-r11,ip,lr}}
    b 0x2c964
 """)
 # Reject sentinel requests unless GU identifies exactly one compatible
 # setup class in this monster's families, with the requested kind in range.
 put(0x181e00,f"""
    push {{r4-r11,ip,lr}}
    mov r0,r10
    ldr r1,[r0]
    cmp r1,#0
    beq bad
    ldr ip,[r1,#20]
    cmp ip,#0
    beq bad
    blx ip
    cmp r0,#0
    beq bad
    mov r1,#0
    mvn r4,#0
    {load('r9',SHT+4)}
    add r9,r6,r9
 each:
    add r2,r8,r1,lsl #4
    ldr r3,[r2]
    cmp r3,r5
    bne next
    ldr r2,[r2,#12]
    ldr r3,[r10,#8]
    cmp r3,r2
    bhs next
    ldr r3,[r7,r1,lsl #2]
    sub r3,r3,#1
    cmp r3,#412
    bhs next
    add r2,r3,r3,lsl #1
    ldr r2,[r9,r2,lsl #2]
    cmp r0,r2
    bne next
    cmn r4,#1
    bne bad
    mov r4,r3
 next:
    add r1,r1,#1
    cmp r1,#8
    blo each
    mov r0,r4
    pop {{r4-r11,ip,pc}}
 bad:
    mvn r0,#0
    pop {{r4-r11,ip,pc}}
 """)
 # Read substitution, never edit the shared manager. Clear on entry, on
 # read and on every exit (including dead-owner/full-pool rejection).
 for site,old,dst in [(0x6d4c,0x2c8dc,0x181ca0),(0x6ddc,0x2cfc8,0x181cd0)]:
  put(site,f'bl {dst}',f'bl {old}')
  put(dst,relative('r2',dst,RAM+36)+f'mov r1,#0\nstr r1,[r2]\nstr r1,[r2,#4]\nb {old}')
 put(0x6dac,'b 0x181d00','ldr r7,[r1,#0x1c]')
 put(0x181d00,'''push {r2,r3}
    ldr r7,[r1,#0x1c]
 '''+relative('r2',0x181d08,RAM+36)+'''
    ldr r3,[r2]
    cmp r3,r1
    ldreq r7,[r2,#4]
    mov r3,#0
    str r3,[r2]
    str r3,[r2,#4]
    pop {r2,r3}
    cmp r3,r3
    b 0x6db0
 ''')
 for j in range(3):
  start,_,n=struct.unpack_from('<III',buf,16+16*j);off=0xa0+j*32
  if any(buf[off:off+32]):buf[off:off+32]=sha256(buf[start:start+n]).digest()
 return bytes(buf)
def limits(b,o):
 w=f.u(b,o);assert w&0xfff00000==0xe3000000 and 3282<=w&4095<=3284
 struct.pack_into('<I',b,o,w+8)
def ips9():
 b=bytearray(base(f.IPS));todo=f.BOUNDS.copy()
 note={0x5246bc,0x524750,0x55ff3c,0x55ff84,0x5b0cb8}
 i=5
 while i<len(b)-4:
  a,n=struct.unpack_from('>IH',b,i);a-=256
  if a in note:
   assert n==4 and b[i+6]==(162 if a==0x55ff3c else 163)
   b[i+6]+=2;note.remove(a)
  for k in list(todo):
   if a<=k and k+4<=a+n:limits(b,i+6+k-a);todo.remove(k)
  i+=6+n
 assert not todo and not note and i==len(b)-4
 return bytes(b)
WFILE=NX+'arc/enemy/em085_13.arc'
BFILE=NX+'arc/enemy/em085_02.arc'
def bnames():
 x=next(b for tag,b in f.sections(base(NX+'mhgu_de/great_baggi.bin'))if tag==b'FILE')
 return {(h,t):f.u(x)+j for j,(h,t) in enumerate(struct.iter_unpack('<II',x[212:]))}
def wrog9():
 # Stock Baggi remains available under all of the original DE keys.
 d={(n,t):b for n,t,b in arc(read(BFILE[len(NX):]))}
 names=bnames();rows=[];redirects=[]
 for n,t,b in arc(base(WFILE)):
  ismodel=n.startswith('enemy/em085/em085_02/mod/') and t in (MOD,MRL,TEX)
  other=n.startswith('enemy/') and (hashpath(n),t)in names and b!=d.get((n,t))
  native=n.endswith(('em085_00_bodydata','em085_00_dttune'))
  missile=n.startswith('shell/em/em085_02_') or n=='effect/pel/em/em085_02u'
  if ismodel or other or native or missile:
   nn=n.replace('em085_02','em085_13').replace('em085_00','em085_13')
   assert n!=nn
   if t in (MRL,DEF):b=b.replace(b'em085_02',b'em085_13')
   rows.append((nn,t,b))
   if (hashpath(n),t) in names:
    redirects.append((names[hashpath(n),t],hashpath(nn),t))
   rows.append((n,t,d[n,t]))
  else:rows.append((n,t,b))
 assert any(i==70080 for i,a,t in redirects)
 assert len(set((n,t)for n,t,b in rows))==len(rows)
 return rows,redirects
def notes9():
 return notes6()[:-16]+b''.join(struct.pack('<IHBBHHBBBB',idx,0xc00+h,10 if h==55 else 11,6 if h==55 else 5,idx-34,65535,3,1,1,0)for m,h,idx,cell in NEW.values())+notes6()[-16:]
def module9():
 assert runtime8.module8()==mod3
 b=bytearray(reload9())
 def put(at,new,old=None):
  def code(src):return asm(at,src)if isinstance(src,str)else src
  a=code(new);x=code(old)if old is not None else bytes(len(a))
  assert a and len(x)==len(a) and b[at+256:at+256+len(a)]==x,(hex(at),len(a),len(x),b[at+256:at+256+len(a)].hex()[:24],x.hex()[:24])
  b[at+256:at+256+len(a)]=a
 for a in (0x14448,0x144dc,0x14578):limits(b,256+a)
 for a,op in [(0xf2d8,'mov r0'),(0xf2f0,'mov r1'),(0xf310,'mov r1'),(0xf3e8,'cmp r2'),(0xf75c,'mov r2')]:
  put(a,f'{op},#{POOL}',f'{op},#0x190000')
 put(0x17a004,'mov r3,#36','mov r3,#34')
 put(0x17a080,struct.pack('<2H',RUST,SAND))
 put(0x17ca40,struct.pack('<H',11102),struct.pack('<H',11201))
 put(0x17cb2a,b'\x65',b'\x64')
 for at in (0x18050c,0x18052c):put(at,'moveq r2,#0','moveq r2,#14')
 put(0x17ca00,'b 0x181f40','ldr r1,[r0,#8]')
 put(0x181f40,'''ldr r1,[r0,#8]
    movw r2,#11252
    cmp r1,r2
    beq 0x181400
    sub r2,r2,#1
    cmp r1,r2
    movweq r1,#11405
    beq 0x17a130
    b 0x17ca04''')
 put(0x17ab10,'b 0x181f80','b 0x17cb00')
 put(0x181f80,'''cmp r1,#51
    moveq r1,#98
    beq 0x17ab24
    cmp r1,#52
    moveq r1,#99
    beq 0x17ab24
    b 0x17cb00''')
 for j,(site,r,tmp,org)in enumerate([(0x17a200,0,2,11278),(0x17a304,7,3,11278),(0x17cc08,0,1,11263),(0x17aa0c,1,2,11278)]):
  at=0x182000+32*j
  op=f'movw r{tmp},#{org}'
  put(site,f'b {at}',op)
  put(at,f'''movw r{tmp},#11251
    cmp r{r},r{tmp}
    add r{tmp},r{tmp},#1
    cmpne r{r},r{tmp}
    movweq r{r},#11199
    {op}
    b {site+4}''')
 put(0x17cc90,'b 0x182080','movw r2,#11278')
 put(0x182080,'''movw r2,#11251
   sub r2,r5,r2
   cmp r2,#1
   bls 0x17c010
   movw r2,#11278
   b 0x17c004''')
 put(0x17ce40,'b 0x1820c0','movw r1,#11263')
 put(0x1820c0,'''movw r1,#11251
    sub r1,r0,r1
    cmp r1,#1
    movwhi r1,#11263
    bhi 0x17ce44
    mov r0,r1
 '''+relative('r1',0x1820d8,0x17d600)+relative('r2',0x1820e4,0x250480)+'b 0x17ce70')
 for j,(m,h,idx,c)in enumerate(NEW.values()):
  put(0x17d600+32*j,struct.pack('<16H',h,h,*[hr.mask(hr.links(m).get(a,[]))for a in range(14)]))
 # Preserve all GU spawns outside the named hunts. Normalize the Baggi hunt
 # on Tundra even when a previously selected Wroggi skin has persisted.
 put(0x180700,'b 0x182100','movw r3,#11293')
 put(0x182100,'''movw r3,#11251
    cmp r0,r3
    cmpeq r2,#55
    beq 0x180724
    movw r3,#11252
    cmp r0,r3
    cmpeq r2,#42
    beq 0x180724
    movw r3,#11156
    cmp r0,r3
    bne orig
    movw r3,#0xd55
    cmp r2,r3
    cmpne r2,#85
    bne orig
    bic r1,r1,#0xf00
    orr r1,r1,#0x200
    str r1,[r4,#12]
    b 0x17a45c
 orig:
    movw r3,#11293
    b 0x180704''')
 put(0x180780,'b 0x182180','ldrh r1,[r0,#4]')
 put(0x182180,'ldrh r1,[r0,#4]\n'+''.join(f'movw r3,#{0xc00+h}\ncmp r1,r3\nmovweq r2,#{idx}\nbeq 0x17fc48\n'for m,h,idx,cell in NEW.values())+'b 0x180784')
 put(0x1807c0,'b 0x1821c0','movw r2,#11293')
 put(0x1821c0,''.join(f'movw r2,#{q}\ncmp r0,r2\ncmpeq r1,#{h}\nmovweq r1,#{idx}\nbeq 0x1807f0\n'for q,(m,h,idx,cell) in NEW.items())+'movw r2,#11293\nb 0x1807c4')
 put(0x180820,'b 0x182200','ldrh r1,[r0,#4]')
 put(0x182200,'''ldrh r1,[r0,#4]
    cmp r1,#55
    cmpne r1,#42
    bne 0x180824
    ldr r2,[r0]
    cmp r2,#0
    beq 0x17f400
    ldr r2,[r2,#164]
    cmp r2,#0
    beq 0x17f400
    ldrb r2,[r2,#44]
    cmp r2,#4
    bne 0x17f400
    push {r4,lr}
    mov r4,r0
    bl 0x108c0
    ldrh r1,[r4,#4]
    cmp r1,#55
    movweq r2,#11251
    movwne r2,#11252
    cmp r0,r2
    mov r0,r4
    pop {r4,lr}
    bne 0x17f400
    cmp r1,#55
    beq 0x182280
    b 0x1822a0''')
 for at,key,h in [(0x182280,0x17d200,55),(0x1822a0,0x17d400,42)]:
  put(at,relative('r2',at,key)+'str r2,[r0]\nmov r0,#1\nbx lr');put(key,bonus6(h))
 put(0x17fa24,'mov r3,#40','mov r3,#32')
 put(0x17fa44,'cmp r3,#165','cmp r3,#163')
 put(0x17fbbc,'cmp r1,#165','cmp r1,#163')
 put(0x180100,notes9(),notes6()+bytes(32))
 put(0x180900,'b 0x1822c0','uxth r1,r1')
 put(0x1822c0,'uxth r1,r1\n'+''.join(f'movw r3,#{0xc00+h}\ncmp r1,r3\nmovweq r0,#{196+cell}\nbxeq lr\n'for m,h,idx,cell in NEW.values())+'b 0x180904')
 for i in range(5):
  loc=0x180940+64*i;dst=0x182300+64*i
  put(loc,f'b {dst}','ldrh r1,[r0,#4]')
  put(dst,'ldrh r1,[r0,#4]\n'+''.join(f'movw r3,#{0xc00+h}\ncmp r1,r3\nmoveq r1,#{h}\nstrheq r1,[r0,#4]\n'for m,h,idx,cell in NEW.values())+f'b {loc+4}')
 put(0x180ac0,'b 0x182440','ldr r1,[r0,#12]')
 put(0x182440,'''ldr r1,[r0,#12]
    cmp r1,#42
    cmpne r1,#123
    cmpne r1,#125
    bne 0x180ac4
    ldr r2,[r0,#72]
    cmp r2,#0
    beq 0x1c0e0
    ldr r3,[r2]
    cmp r3,#2
    ldreq r3,[r2,#4]
    cmpeq r3,#7
    bne 0x1c0e0
    push {r4,lr}
    mov r4,r0
    bl 0x108c0
    ldr r1,[r4,#12]
    movw r2,#11251
    cmp r0,r2
    cmpeq r1,#42
    moveq r1,#240
    movw r2,#11252
    cmp r0,r2
    bne exitcam
    cmp r1,#123
    cmpne r1,#125
    moveq r1,#241
 exitcam:
    str r1,[r4,#12]
    mov r0,r4
    pop {r4,lr}
    b 0x1c0e0''')
 # Isolate the DE FileID lookups for Wroggi by quest, preserving DE's
 # native loader on every unrelated lookup and any failed acquisition.
 redirects=wrog9()[1]
 put(0x7ac,'bl 0x182500','bl 0x180300')
 put(0x182500,'''ldr r1,[r0,#4]
    movw r2,#4544
    movt r2,#1
    sub r2,r1,r2
    cmp r2,#14
    bhi 0x182900
    push {r4-r6,lr}
    mov r4,r0
    mov r5,r1
    bl 0x108c0
    movw r1,#11276
    cmp r0,r1
    bne 0x1825e0
    b 0x182540''')
 put(0x182540,relative('r6',0x182540,0x17d640)+'''loop:
    ldr r1,[r6],#12
    cmp r1,#0
    beq 0x1825e0
    cmp r1,r5
    bne loop
    b 0x182570''')
 put(0x17d640,b''.join(struct.pack('<III',*row)for row in redirects)+bytes(12))
 put(0x182570,relative('r0',0x182570,0x2126a64-0x2715000)+'''
    ldr r0,[r0]
    cmp r0,#0
    beq 0x1825e0
    ldr r1,[r0]
    ldr ip,[r1,#0x38]
    ldr r2,[r6,#-8]
    ldr r3,[r6,#-4]
    blx ip
    cmp r0,#0
    beq 0x1825e0
    str r0,[r4]
    mov r0,#1
    pop {r4-r6,pc}''')
 put(0x1825e0,'mov r0,r4\npop {r4-r6,lr}\nb 0x180300')
 # Reuse the verified Steel board insertion, chaining to the old routine.
 # GU BodyData and DtTune have ordinary file IDs. Identify by the
 # actual native path/type and keep the whole pair unchanged in Baggi.
 body='enemy/body_data/em085_00_bodydata';tune='enemy/dt_tune/em085_00_dttune'
 put(0x182900,relative('r2',0x182900,FID-0x2715000)+f'''
    cmp r1,#0
    beq 0x180300
    {load('r3',0x106d0)}
    cmp r1,r3
    bhi 0x180300
    add r2,r2,r1,lsl #3
    ldr r3,[r2]
    {load('r1',hashpath(body))}
    cmp r1,r3
    beq body
    {load('r1',hashpath(tune))}
    cmp r1,r3
    bne 0x180300
    ldr r3,[r2,#4]
    {load('r1',0x48e8ac29)}
    cmp r1,r3
    bne 0x180300
    mov r2,#12
    b go
 body:
    ldr r3,[r2,#4]
    {load('r1',0x1ac7b52d)}
    cmp r1,r3
    bne 0x180300
    mov r2,#0
 go:
    push {{r4-r6,lr}}
    mov r4,r0
    mov r5,r2
    bl 0x108c0
    movw r1,#11276
    cmp r0,r1
    bne 0x1825e0
    b 0x1829c0''')
 put(0x1829c0,relative('r6',0x1829c0,0x17d70c)+'add r6,r6,r5\nb 0x182570')
 put(0x17d700,b''.join(struct.pack('<III',0,hashpath(n.replace('em085_00','em085_13')),t)for n,t in ((body,0x1ac7b52d),(tune,0x48e8ac29))))
 put(0x126b0,'b 0x182600','b 0x181540')
 main_call=fix7.main_call
 for i,(anchor,star,target) in enumerate([(11304,13,SAND),(11404,14,RUST),(11102,11,11277)]):
  addr=0x182600+0x100*i
  nxt=addr+0x100 if i<2 else 0x181540
  block=inspect.getsource(fix7.module7).split('put(0x181540,f"""')[1].split('"""')[0].replace('0x18158c',str(addr+0x4c)).replace('#11303','#'+str(anchor)).replace('#13','#'+str(star)).replace('{STEEL}',str(target)).replace('0x1530dc',str(nxt))
  put(addr,eval('f"""'+block+'"""'))
 for j in range(3):
  start,_,n=struct.unpack_from('<III',b,16+16*j);off=0xa0+j*32
  if any(b[off:off+32]):b[off:off+32]=sha256(b[start:start+n]).digest()
 return bytes(b)
if __name__=='__main__':
 b=module9();print(len(b),s.Sim(b).table()[-3:],len(ips9()))
