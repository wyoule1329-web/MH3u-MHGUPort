"""Check loaded tables, game limits and item lookups for the v3 patch."""
from siegecheck import *
from expansion import original,entries,limit,notes_sites,IPS
from actor import ROOT
from catalog import tables
from gearinfo import spec
from routing import armor_bits,weapon_bits
from mod import up
ips=(Path('Patch/exefs')/IPS).read_bytes()
def words(z):return {pc:buf for pc,pos,buf in entries(z)}
old=words(original());cur=words(ips)
assert cur.keys()==old.keys()
assert {pc for pc in old if old[pc]!=cur[pc]}==set(limit)|notes_sites
for pc in limit:
 num,=struct.unpack('<I',cur[pc]);assert num&0xfff==limit[pc]+12
for pc in notes_sites:assert cur[pc][0]==168
assert cur[0x55ff3c][0]==168
print('PASS 27 item limit and buffer instructions, five Notes bounds including even-pair limit. All other IPS entries match.')
ch=mem+0x30000
def character(ns=d):
 c=machine(ns)
 w(c,main+0x1897f78,ch)
 c.mem_write(ch,bytes(0x5000))
 return c
def obtained(c,mode,item):
 c.reg_write(UC_ARM_REG_R0,mem+0x50000)
 c.reg_write(UC_ARM_REG_R1,item)
 c.reg_write(UC_ARM_REG_LR,mem+0x71000)
 pc=base+0xaca8+32*mode
 c.emu_start(pc,mem+0x71000,count=1024)
 assert c.reg_read(UC_ARM_REG_PC)==mem+0x71000 and c.reg_read(UC_ARM_REG_SP)==sp
 return c.reg_read(UC_ARM_REG_R0)
c=character(Path('base/subsdk1').read_bytes())
for i in range(3292,3304):
 obtained(c,0,i);assert not obtained(c,2,i)
c=character()
for i in [3291,*range(3292,3304),3304,3312,4095]:
 assert not obtained(c,2,i)
 obtained(c,0,i)
 assert obtained(c,2,i)==int(i<3304)
mask=int.from_bytes(c.mem_read(ch+0x3700,512),'little')
assert mask==8191<<(3291-3008)
for i in range(3291,3304):
 obtained(c,1,i)
 assert not obtained(c,2,i)
assert not any(c.mem_read(ch,0x5000))
print('PASS reproduced old rejection of items 3292–3303. Patched ARM set, test and clear accept through 3303. Out-of-range IDs rejected and all neighboring character data preserved.')
allrows=list(tables((ROOT/'mhgu_de/tundra.bin').read_bytes()))
def last(k):
 return [(i,n,d)for tag,i,n,h,d in allrows if tag==k][-1]
def tab(k):return last('table'+chr(92)+k)
assert last('GMD/HN_MonsterListMsg')[:2]==(264,2)
assert all('Great Desert' in z for z in last('GMD/HN_MonsterListMsg')[2][::2])
assert all('crystal' in z for z in last('GMD/HN_MonsterListMsg')[2][1::2])
assert last('GMD/monsterName')[2]==['Jhen Mohran','Hallowed Jhen Mohran']*7
it0,n,raw=tab('itemData')
ids={up('<I',raw,j*44)[0] for j in range(n)}
assert ids==set(range(3292,3304))
def listed(cat,bit):
 c.reg_write(UC_ARM_REG_R0,ch)
 c.reg_write(UC_ARM_REG_R1,cat);c.reg_write(UC_ARM_REG_R2,bit)
 c.reg_write(UC_ARM_REG_LR,mem+0x71000)
 c.emu_start(base+0x7880,mem+0x71000,count=100)
 assert c.reg_read(UC_ARM_REG_PC)==mem+0x71000 and c.reg_read(UC_ARM_REG_SP)==sp
 return c.reg_read(UC_ARM_REG_R0)
checks=0
def recipe(cat,i,sub,row,start,h):
 global checks
 assert listed(cat,i*4+sub)==1
 req=list(struct.iter_unpack('<HBB',row[start:start+16]))
 assert len(req)==4 and len({item for item,num,key in req})==4
 for j,(item,num,key)in enumerate(req):
  assert 0<item<3304 and item in ids|{331} and num>0 and key==(2 if j==0 else 0)
  checks+=1
 assert up('<HH',row,start+20)==((3303 if h else 3299),2)
 return req
for j in range(5):
 i,num,payload=tab('armorCreateA%02d'%j)
 assert num==2
 for h in [0,1]:
  row=payload[h*42:h*42+42]
  assert up('<2H',row)==(1412+2*h,1413+2*h)
  for sub in [0,1]:recipe(j+1,i+h,sub,row,10,h)
for n,_,slot in spec:
 i,num,payload=tab('weaponCreateW%02d'%n)
 assert num=={1:3,4:2}.get(n,1)
 for j in range(num):
  row=payload[j*38:j*38+38];req=recipe(n+7,i+j,0,row,6,j>0)
  assert (req[0][0]==3294)==(j==0)
  name=last('GMD/weapon%02dMsgData'%n)[2][6*j]
  print('  W%02d'%n,name,'→',', '.join('%d × %d'%(x,y) for x,y,_ in req))
assert checks==120 and not any(c.mem_read(ch,0x5000))
print('PASS twenty armor and ten weapon listing reads without prior flags. 120 valid recipe entries, positive amounts, scrap present.')
