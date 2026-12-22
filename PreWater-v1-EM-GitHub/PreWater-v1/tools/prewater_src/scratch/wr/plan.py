from refs import *
import re,capstone
b=get(f.SUB)[256:]
for m in re.finditer(b'\x00{230,}',b[0x17c000:0x184000]):print(hex(m.start()+0x17c000),hex(m.end()+0x17c000))
for p in (0x17ca00,0x17cb00,0x17cd00,0x17ce40,0x17d000,0x179000,0x179400):
 print(hex(p),' '.join('%x:%s%s'%(x.address,x.mnemonic,x.op_str) for x in capstone.Cs(0,0).disasm(b[p:p+(136 if p==0x17d000 else 24)],p)))
d=gear()
for key in ['armorSeriesData','weapon07MsgData','weapon10MsgData','weapon01MsgData','weapon02MsgData','weapon06MsgData']:
 r=d.stock[key+'_eng']
 names=[s.decode()for s in r[-f.u(r,32):].split(b'\0')]; am=key.startswith('armor')
 print(key,[(i,s,(d.existing(key)[i][106] if am else 0))for i,s in enumerate(names[::10 if am else 6])if any(t in s for t in (['Jaggi','Iopre','Ludro','Veloci','Genpr','Tetsu','Arzuros','Wroggi'] if am else ['Ludro','Poison','Iron','Fatal','Venom','Revolver','Veloci','Iodrome','Sponge','Royal','Bone','Ananta']))][-22:])
for k in ['Helm','Body','Arm','Waist','Leg']:
 print(k,[(i,n)for i,n in enumerate(d.text[0][k])if ('Wroggi' in n and n.endswith(' X'))or ('Ludroth'in n and n.endswith(' Z'))])
