"""Jhen G4 v3. Expand only the verified offsets of the supplied PreWater build."""
from mod import *
IPS='FB08F1D20FD1204FE7070672777F869B.ips'
def original():
 return az.read(next(k for k in az.namelist() if k.endswith('/exefs/'+IPS)))
def entries(d):
 assert d[:5]==b'IPS32' and d[-4:]==b'EEOF'
 p=5
 while d[p:p+4]!=b'EEOF':
  addr,n=up('>IH',d,p);p+=6
  yield addr-256,p,d[p:p+n]
  p+=n or 3
 assert p+4==len(d)
# GU 1.4 shop and result object. The capacity, final ID, and upper
# bound for ID-1 differ. Do not edit sentinels or the save bit width.
limit_sites=[0x6F3DF8,0x6F90F4,0x6FA504,0x6FA7EC,0x6FBA28,0x6FCEBC,0x6FCF98,0x6FCFB0,0x6FD020,0x6FD0E0,0x6FD19C,
 0x7054E8,0x709438,0x7094EC,0x7094F4,0x72F2B0,0x72F890,0x72FA24,0x72FBF4,0x744394,0x78D9E4,
 0x383F14,0x383F38,0x383F78,0x383F88,0x383F9C,0x383FD8]
limit={i:3290 for i in limit_sites}
limit.update({i:3291 for i in (0x6fd0e0,0x383f14,0x383f78)})
limit.update({i:3292 for i in (0x744394,0x383f38,0x383f88,0x383f9c,0x383fd8)})
notes_sites={0x55ff3c,0x5246bc,0x524750,0x55ff84,0x5b0cb8}
def ips():
 data=original();out=bytearray(data);left=set(limit)|notes_sites
 for pc,p,z in entries(data):
  if pc not in left:continue
  left.remove(pc)
  assert len(z)==4
  w=up('<I',z)[0]
  if pc in notes_sites:
   assert w&0xfff0ffff==0xe35000a6
   w+=2
  else:
   assert w&0xffff0fff==0xe3000000|limit[pc]
   w+=12
  out[p:p+4]=pk('<I',w)
 assert not left
 return bytes(out)
def extend(op,free,setat):
 # The extension store has room for 4096 bits starting at item 3008.
 for pc in [0x14448,0x144dc]:op(pc,'movw r3,#3290','movw r3,#3302')
 op(0x14578,'movw r1,#3291','movw r1,#3303')
 # Append Hunter's Notes entry 166 and a nonmatching padding record.
 end=pk('<4I',0,0xffffffff,0,0)
 setat(0x1801a0,end+bytes(32),pk('<IHBBHHBBBB',298,0xc5c,13,7,264,65535,3,0,0,0)+pk('<IHBBHHBBBB',299,0xd5c,13,7,265,65535,3,0,0,0)+end)
 op(0x17fa24,'mov r3,#44','mov r3,#52')
 op(0x17fa44,'cmp r3,#166','cmp r3,#168')
 op(0x17fbbc,'cmp r1,#166','cmp r1,#168')
 # Private ID for the variant store. A result tally can arrive with
 # 092's leased ID. Only owner 33 of that exact slot can use this path.
 setat(0x176c96,bytes(18),pk('<6H',11160,92,0xc5c,11161,92,0xd5c)+bytes(6))
 op(0x17d894,'cmp r2,#40','b #0x178440')
 free(0x178440,'''
  cmp r2,#33
  moveq r6,#92
  beq #0x17d8a0
  cmp r2,#40
  b #0x17d898
 ''')
 # Leave the original saved argument untouched on a fall-through.
 # Look up scale only under the shared class, never the Notes counter.
 op(0x17fe80,'b #0x176460','b #0x178480')
 free(0x178480,'''
  ldrh r1,[r0,#4]
  movw r3,#0xc5c
  cmp r1,r3
  addne r3,r3,#256
  cmpne r1,r3
  moveq r1,#92
  strheq r1,[r0,#4]
  b #0x176460
 ''')
