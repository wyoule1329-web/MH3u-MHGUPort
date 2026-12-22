from find import *
b=live(f.SUB)[256:]
for i in range(0,0x17a000,4):
 x=f.u(b,i)
 if ((x&0xe000000)==0x2000000 and x&0xFF and ((x&0xff)<<(32-((x>>7)&30)))&0xffffffff in (0x180000,0x17fff0,0x17ffff))or x==0x180000:dis(i,4)
for i in (737,739,741,743,927,929,931,933):
 b=ELF.read_bytes();print(i,b[0xeef4d8+20*i:0xeef4d8+20*i+20].hex())
for m in (55,60,'em045_00','em037_00'):
 rows=mon(m)
 for n,t,b in rows:
  if n.endswith(('em_status00','_dttune')):
   q=b.find(bytes([100]*10));print(m,'zones',q,[(i,list(b[i:i+10]))for i in range(q-110,q,10)])
  if n.endswith('em_hitdata00'):print('Cafe Hit',b[:80].hex())
  if n.endswith('attackdata') or b.startswith(b'HDS\0'):print(n,b[:16].hex(),len(b))
  if 'hagi_s4' in n:print(n,[f.h(b,i+2)for i in range(26,len(b),4) if b[i] not in (0,255)])
  if m=='em045_00' and t==TEX and ('enemy/'in n or 'em045' in n):print(n,tex.parse(b)['width'])
