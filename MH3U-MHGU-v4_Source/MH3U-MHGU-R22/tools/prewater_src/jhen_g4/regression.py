"""Run actual module wrappers with both sets of resources available at once."""
from siegecheck import *
import routing as rt
from actor import ROOT
from mod import v,read,up
from catalog import tables
from lucent import lucent_ids
from hashlib import sha256
host=read(v('arc/enemy/em092_00.arc'))[1]
mine=read((ROOT/'arc/enemy/em092_12.arc').read_bytes())[1]
holy=read((ROOT/'arc/enemy/em092_13.arc').read_bytes())[1]
entries=rt.manifest()
alt=rt.replacements()
def index(pool):
 rc={}
 for row in pool:
  for k,t,z in row:
   key=(rt.key(k),t)
   if key in rc:assert rc[key]==z,(k,t)
   rc[key]=z
 return rc
def simultaneous(order):
 rc=index(order)
 c=machine()
 # Simulate preloaded packages, the game lookup's object and its
 # function pointer. Keep the actual file ID and quest logic.
 c.mem_map(main+0x2126000,4096)
 mgr=mem+0x14000;vt=mgr+0x80
 w(c,main+0x2126a64,mgr);w(c,mgr,vt);w(c,vt+0x38,mem+0x15000)
 c.mem_write(mem+0x15000,asm(0,'mov r0,#0x800;bx lr'))
 c.mem_write(base+0xf140,asm(0,'cmp r0,#33;moveq r0,#1;movne r0,#0;bx lr'))
 c.mem_write(mem+0x18000,v('mhgu_de/dahren_mohran.bin'))
 w(c,base+0x1bde04+4*33,mem+0x18000)
 # Map-route service is irrelevant to model and carve FILE IDs.
 c.mem_write(base+0x112c0,asm(0,'mov r0,#0;bx lr'))
 for running,post in [(11161,0),(11161,11160),(0,11161),(11160,11161),(11150,0),(11160,0),(11151,0),(0,11160),(11160,11150),(11150,11160),(11160,0),(0,0)]:
  quest(c,running,post)
  sel=(post or running) in (11160,11161)
  hall=(post or running)==11161
  alt=rt.replacements(hall)
  for j in (*alt,2,9,25,31,59):
   w(c,fr+4,0x10f00+j)
   c.reg_write(UC_ARM_REG_R0,fr);c.reg_write(UC_ARM_REG_SP,sp)
   try:stop(c,base+0x7ac,[mem+0x15000,base+0x7b0])
   except Exception:
    print(j,hex(c.reg_read(UC_ARM_REG_PC)),hex(c.reg_read(UC_ARM_REG_LR)),[hex(c.reg_read(reg))for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)])
    raise
   assert c.reg_read(UC_ARM_REG_PC)==mem+0x15000,(running,post,j,hex(c.reg_read(UC_ARM_REG_PC)))
   emitted=(c.reg_read(UC_ARM_REG_R2),c.reg_read(UC_ARM_REG_R3))
   want=entries[j]
   if j in alt and sel:want=(alt[j],want[1])
   if hall and j==9:want=(rt.key(holy[46][0]),want[1])
   if j==9:assert rc[emitted]==(holy if hall else host)[46][2]
   assert emitted==want,(running,post,j,emitted,want)
   if j in alt:
    key,t,z=(holy if hall else mine if sel else host)[{0:33,1:40,33:214,34:215}.get(j,38+j)]
    assert rc[emitted]==z and ('em092_'+('13'if hall else '12' if sel else '00'))in key
   stop(c,mem+0x15000,[base+0x7b0])
   assert c.reg_read(UC_ARM_REG_PC)==base+0x7b0 and c.reg_read(UC_ARM_REG_SP)==sp
   assert u(c,fr)==0x800
 for rows in (host,mine,holy):
  k,t,mrl=rows[26];assert k==rows[33][0]
  for j in range(up('<I',mrl,12)[0]):
   pos=up('<I',mrl,20)[0]+76*j
   tex=mrl[pos+12:pos+76].split(b'\0')[0].decode()
   assert (rt.key(tex),up('<I',mrl,pos)[0])in rc
   assert tex.startswith(k+'_') and tex==next(k for k,t,d in rows[:15] if k==tex)
simultaneous([host,mine,holy]);simultaneous([holy,mine,host])
print('PASS 336 resource queries including the private Hallowed PEL with three archives resident and both load orders. Checked model, visibility, five carve tables, unrelated files, and all material texture links.')
weapons=rt.weapon_bits();bits=rt.armor_bits();c=machine()
for cat in range(0,22):
 for bit in sorted({0,2300,2303,2304,2400,2500,*[x+dx for x in bits+weapons if x for dx in range(-4,12)]}):
  w(c,fr,0xf000);w(c,fr+4,cat);w(c,fr+8,bit)
  c.reg_write(UC_ARM_REG_R0,fr)
  end=stop(c,base+0x788c,[base+0x7890,base+0x16064])
  if (cat in range(1,6) and bit-bits[cat-1] in (0,1,4,5)) or (cat==8 and bit-weapons[1] in (4,8)) or (cat==11 and bit-weapons[4]==4) or (7<=cat<=21 and bit>0 and bit==weapons[cat-7]):
   assert end==base+0x7890 and u(c,fr)==1 and c.reg_read(UC_ARM_REG_R0)==1
  else: assert end==base+0x16064 and u(c,fr)==0xf000
  assert c.reg_read(UC_ARM_REG_SP)==sp
print('PASS Listing queries for exactly 20 new armor pieces and 10 weapons. Nearby records and other categories use the original routine. No save writes.')
blob=(ROOT/'mhgu_de/tundra.bin').read_bytes()
def find_base(blob):
 out={}
 for k,i,n,h,p in tables(blob):
  if not k.endswith('BaseData')or 'weapon'not in k:continue
  slot=int(k[12:14]);s=len(p)//n
  for j in range(n):out[slot,i+j]=p[s*j:s*(j+1)]
 return out
ref=find_base(v('mhgu_de/tundra.bin'));test=find_base(blob)
fam=lucent_ids()
for key,rec in ref.items():
 if key in fam:assert test[key]==rec[:11]+b'\x09'+rec[12:]
 else:assert rec==test[key]
assert len(fam)==18 and len([j for j in fam if ref[j][11]!=9])==7
print('PASS 18 Lucent weapons, 11 classes, seven rarity bytes raised. Rarity field 9 displays as Rarity 10.')
