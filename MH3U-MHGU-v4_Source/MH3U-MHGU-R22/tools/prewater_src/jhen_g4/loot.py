from mod import *
from catalog import sections
# Convert the entire family, including high-rank secondary rewards.
ids={3173:3292,3174:3292,3175:3293,3176:3293,3177:3295,3178:3295,3179:3294,3180:3294,3181:3297,3182:3298,3183:3298,3184:3292,3185:3293,3186:3294,3187:3295,3188:3296,3189:3299,3190:3299}
hitems={3292:3300,3293:3301,3295:3302,3299:3303}
def remap(d,start,h=False):
 d=bytearray(d)
 for i in range(start,len(d)-1,4):
  key=up('<H',d,i)[0]
  if key in ids:d[i:i+2]=pk('<H',hitems.get(ids[key],ids[key]) if h else ids[key])
 return bytes(d)
def record(h=False):
 data=bytearray(468)
 r=remap(dict(sections(v('mhgu_de/dahren_mohran.bin')))['BUI4'],18,h)
 assert len(r)==104 and r[8:12]==bytes((20,30,40,50))
 data[4:6]=pk('<H',92);data[6:10]=r[8:12];data[24:28]=r[12:16]
 data[42:42+len(r)-16]=r[16:]
 return bytes(data)
def rewards(op,free,setat):
 p=0x17ad00;data=record()
 setat(p,bytes(len(data)),data)
 setat(0x17b9c0,bytes(468),record(True))
 # Reuse the PreWater result callback, before Sand/Rust selection.
 op(0x180820,'b #0x182200','b #0x177d40')
 free(0x177d40,"""
   ldrh r1,[r0,#4]
   cmp r1,#92
   cmpne r1,#12
   movwne r2,#0xc5c
   cmpne r1,r2
   movwne r2,#0xd5c
   cmpne r1,r2
   bne #0x182200
   ldr r2,[r0]
   cmp r2,#0
   beq #0x182200
   ldr r2,[r2,#0xa4]
   cmp r2,#0
   beq #0x182200
   ldrb r2,[r2,#44]
   cmp r2,#4
   bne #0x182200
   push {r4,lr}
   mov r4,r0
   bl #0x108c0
   movw r1,#11160
   sub r2,r0,r1
   cmp r2,#1
   mov r0,r4
   pop {r4,lr}
   bhi #0x182200
   beq #0x177de0
   b #0x177dc0
 """)
 offset=(p-0x177dd0)&0xffffffff
 free(0x177dc0,f'movw r2,#{offset&65535};movt r2,#{offset>>16};add r2,pc,r2;str r2,[r0];mov r0,#1;bx lr')
 offset=0x17b9c0-0x177df0
 free(0x177de0,f'movw r2,#{offset};movt r2,#0;add r2,pc,r2;str r2,[r0];mov r0,#1;bx lr')
