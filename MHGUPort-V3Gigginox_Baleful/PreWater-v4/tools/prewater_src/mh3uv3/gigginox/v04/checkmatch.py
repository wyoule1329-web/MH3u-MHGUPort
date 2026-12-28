from siegecheck import *
import paths4
def test(code,q,posted,actor,kind=48):
 c=init(code);quest(c,q,posted)
 c.reg_write(UC_ARM_REG_R4,fr);c.reg_write(UC_ARM_REG_R6,kind)
 w(c,fr+12,0x77770000|actor)
 p=stop(c,base+0x17f200,[base+0x17a45c,base+0x17c93c])
 return u(c,fr+12),p
old=(paths4.src/paths4.ns).read_bytes()
for q,posted in [(11162,0),(0,11162),(11162,11159),(11159,0),(11156,0),(11277,0),(11298,0),(11162,11298),(0,0)]:
 for actor in [0x102c,0x1022,0x1028,0x1031,3,0xc03,0x5c,0x55]:
  got=test(d,q,posted,actor)
  expected=(0x77771c2c,base+0x17a45c) if actor==0x102c and (posted or q)==11162 else test(old,q,posted,actor)
  assert got==expected,(q,posted,actor,got,expected)
for kind in (49,54,55,56,58):
 assert test(old,11162,0,0x102c,kind)==test(d,11162,0,0x102c,kind)
print('PASS 77 ARM routing simulations for solo, posted, unrelated quests and stage requests.')
for q,posted in [(11162,0),(11159,11162),(11159,0),(11162,11159)]:
 for actor in (0x102c,0xc03):
  c=machine();quest(c,q,posted);w(c,fr+4,actor)
  if actor==0x102c and (posted or q)!=11162:
   c.reg_write(UC_ARM_REG_R0,fr);stop(c,base+0x17fc00,[base+0x177500]);continue
  assert call(c,0x17fc00)==1 and u(c,fr)==(301 if actor==0x102c else 300)
print('PASS Giggi and Gigginox names. Other quest lookups fall through unchanged.')
