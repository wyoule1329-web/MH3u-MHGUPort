"""Keep the post-hunt Monster Log on the resolved siege quest.

The port can report the leased slot 0x1064+k, the actor, or the original
stand-in. The two new quests each have exactly one large monster.
"""
def address(pc,reg,dest):
 delta=(dest-pc-16)&0xffffffff
 return f'movw {reg},#{delta&65535};movt {reg},#{delta>>16};add {reg},pc,{reg}'
def install(op,free):
 # The existing result wrapper only substitutes registry 170. Also dress
 # its leased row for the lifetime of the result callback, then restore it.
 op(0x177190,'bl #0x1771a4','bl #0x179a80')
 free(0x179a80,f'''
   push {{r4,r5,r6,r7,r8,lr}}
   ldr r6,[r5]
   movw r7,#11160
   sub r6,r6,r7
   cmp r6,#1
   bhi regular
   b seek
 regular:
   pop {{r4,r5,r6,r7,r8,lr}}
   b #0x1771a4
 seek:
   {address(0x179aa4,'r7',0x1b1cb0)}
   mov r4,#0
 scan:
   ldrb r8,[r7,r4]
   cmp r8,#33
   beq dress
   add r4,r4,#1
   cmp r4,#7
   blo scan
   b regular
 dress:
   {address(0x179ad0,'r7',0x1bce9c+4*105)}
   add r7,r7,r4,lsl #2
   ldr r8,[r7]
   cmp r6,#0
   moveq r4,#216
   movne r4,#245
   str r4,[r7]
   bl #0x1771a4
   str r8,[r7]
   pop {{r4,r5,r6,r7,r8,pc}}
 ''')
 # While inside the result controller, a nested GUI or name function
 # can be the immediate caller. Outside it only accept the result pages.
 # r0 = caller, r1 = ID or ~0 for a sprite. Return 1 for Jhen,
 # 2 for Hallowed, 0 for V4's standard logic.
 free(0x179ca0,f'''
   push {{r4,r5,r6,lr}}
   uxth r4,r1
   bl #0x176480
   cmp r0,#0x38
   cmpne r0,#0x3c
   beq check
   {address(0x179cb8,'r5',0x2504e0)}
   ldr r6,[r5]
   cmp r6,#0
   beq miss
 check:
   movw r5,#65535
   cmp r4,r5
   cmpne r4,#92
   cmpne r4,#12
   beq resolve
   movw r5,#0x1064
   sub r4,r4,r5
   cmp r4,#6
   bhi miss
   {address(0x179cf4,'r5',0x1b1cb0)}
   ldrb r5,[r5,r4]
   cmp r5,#33
   bne miss
 resolve:
   bl #0x177200
   movw r1,#11160
   sub r0,r0,r1
   cmp r0,#1
   addls r0,r0,#1
   popls {{r4,r5,r6,pc}}
 miss:
   mov r0,#0
   pop {{r4,r5,r6,pc}}
 ''')
 # Names are looked up separately, sometimes after hunt globals are gone.
 op(0x17fc00,'b #0x1784c0','b #0x179d80')
 free(0x179d80,'''
   push {r0,r1,r2,lr}
   ldrh r1,[r0,#4]
   ldr r0,[r0,#28]
   bl #0x179ca0
   cmp r0,#1
   pop {r0,r1,r2,lr}
   blo #0x1784c0
   movweq r2,#298
   movwhi r2,#299
   b #0x17fc48
 ''')
 op(0x17fcac,'b #0x178900','b #0x179dc0')
 free(0x179dc0,'''
   push {r0,r1,r2,lr}
   mov r0,lr
   bl #0x179ca0
   cmp r0,#1
   pop {r0,r1,r2,lr}
   blo #0x178900
   moveq r0,#216
   movhi r0,#245
   bx lr
 ''')
 # In the single-monster results panel the incoming icon can be GU's
 # fallback cell. Bind the physical cell before the normal sprite owner hook.
 op(0x7ba4,'bl #0x1794a0','bl #0x179e00')
 free(0x179e00,'''
   push {r0,r1,r2,lr}
   ldr r0,[r0,#28]
   mvn r1,#0
   bl #0x179ca0
   cmp r0,#1
   pop {r0,r1,r2,lr}
   blo #0x1794a0
   moveq r1,#216
   movhi r1,#197
   str r1,[r0,#12]
   b #0x1c0e0
 ''')
