from refs import *
d=gear()
for n,t,b in arc((gu/'eng/arc/resident_eng.arc').read_bytes()):
 if b'Misty Peaks' in b and len(b)<140000:
  rows=b[-f.u(b,32):].split(b'\0')
  print(n,[(i,x[:23])for i,x in enumerate(rows)if b'Misty Peaks' in x][:2],rows[:7] if len(rows[0])<25 else '')
print([(t,len(b),f.u(b))for t,b in f.sections(get(f.TUNDRA))])
print([(a,len(d.existing('weapon%02dBaseData'%a))) for a in f.LINES])
for key in ['Item00','Helm','Body','Lsword2','Sword','Bow','Lbg','Lance','WSword','Axe','Pipe','Lsword','Gunlance','Hammer','Hbg']:
 r=d.text[0].get(key,[])
 print(key,[(i,x)for i,x in enumerate(r) if (key=='Item00' and (469<=i<=483 or 519<=i<=529)) or ('udro' in x or 'roggi' in x or 'Ludr' in x)or (key in ('Lsword2','Sword','Bow','Lbg','Lance','WSword','Axe','Pipe','Lsword','Gunlance','Hammer','Hbg') and any(s in d.text[0][key+'_Exp'][i].lower() for s in ('ludroth','wroggi','purple ludroth')))])
print([j for j in d.stock if 'armor' in j and 'eng' in j][:20])
for m in [45,56]:
 dt=v.data(m)[0x3aabba02]
 for i in range(f.u(dt,8).to_bytes(4,'little')[3]):
  count,off=struct.unpack_from('>II',dt,16+16*i)
  for j in range(count):
   size,start=struct.unpack_from('>II',dt,off+16*j)
   b=dt[start:start+size]
   if b'\x2a\x01' in b and b'\x07\x01' in b:
    print(m,i,j,len(b),[x[0]for x in b.split(b'\x2a\x01')[1:] if x])
