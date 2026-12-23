from n9 import *
a=data();en=a.text[0];elf=ELF.read_bytes()
for j,ids in enumerate([[307,311,304,308,310],[265,269,262,266,268]]):
 for p,kind in enumerate([4,0,1,2,3]):
  o=equip.ptable(elf,0xf05be8+4*kind)+24*ids[p];b=elf[o:o+48]
  print(j,p,b[2],b[26],b[8:14].hex(),[(n,s)for n,s in struct.iter_unpack('>Bb',b[14:24]+b[38:48])if n])
for k,key in enumerate(['Sword','Gs','Hammer','Lance','Hbg','x','Lbg','Lsword2','Axe','Gunlance','Bow','WSword','Pipe']):
 if k==1:key='Sword'
 if k==0:key='Lsword'
 if key not in en:continue
 print(k,key,[(i,x)for i,x in enumerate(en[key])if re.search(r'duram|barioth|sand bari|sandstorm|sandbl|desert|sand |sandy|dust |rust |rusty|sand\b|typhoon|hurricane|\bwind|gale |tornado|cyclone|indigo|gigas|gigant|barren|amber|\btempest',x+' '+en[key+'_Exp'][i],re.I) and i>2][:27])
