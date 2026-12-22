from n9 import *
kn=known()
d=data();a=d.text[0];elf=ELF.read_bytes()
print([k for k in a if 'skill'in k.lower()],[k for k in d.stock if 'skill'in k.lower()])
for k in a:
 if 'skill'in k.lower() and len(a[k])>118:print(k,[a[k][i]for i in (11,114,118,57,32,27)])
for k in d.stock:
 if 'skill'in k.lower() and 'eng'in k:print(k,msg(d.stock[k])[:6])
for k,key,ids in [(0,'Lsword',[93]),(2,'Hammer',[71]),(3,'Lance',[26,51]),(6,'Lbg',[47,79]),(7,'Lsword2',[72]),(8,'Axe',[41]),(10,'Bow',[65])]:
 print(k,len(d.existing(f'weapon{k:02}BaseData')),sorted([i for i in range(90,160) if NX+f'arc/weapon/w{k:02}/{i:03}.arc' not in kn])[:6], [v.name for v in (gu/f'arc/weapon/w{k:02}').glob('*.arc')][:8])
 for num in ids:
  if key not in a:continue
  print(key,[(i,a[key][i],elf[(p:=equip.ptable(elf,0xf02d5c+4*k)+i*(100 if k in (4,6,10)else 28)):p+21].hex())for i in [num,num+1]])
  print(a[key+'_Exp'][num][:85])
 print([(i,n)for i,n in enumerate(msg(d.stock[f'weapon{k:02}MsgData_eng'])[::6])if re.search(r'Duram|Barioth|Tusk|Glacial|Taurus|Giga|Icicle|Blizz|Frost|Gale|Flint|Mountain',n)][:8])
print([(i,v)for i,v in enumerate(msg(d.stock['itemData_eng'])[::2])if i in [*range(1095,1107),*range(1144,1156),2344,2362]])
print([i for i in kn if re.search('/(539|540|545|546)/',i)][:5])
for h in [55,42]:
 print('carve',[(n, sorted(set(f.h(b,o+2)for o in range(26,len(b),4) if b[o]not in(0,255))))for n,t,b in stock(h)if 'hagi_s4'in n])
 print('bonus',[(o, f.h(b,o+2))for b in [bonus6(45)]for o in []])
