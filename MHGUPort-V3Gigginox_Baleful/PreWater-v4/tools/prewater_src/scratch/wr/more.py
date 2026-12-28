from refs import *
d=gear(); a=d.text[0]
for key,lo,hi in [('Item00',519,532),('Lsword2',24,30),('Bow',6,13),('Lbg',32,41),('Sword',13,21),('Lance',50,60)]:
 print(key,[(i,a[key][i])for i in range(lo,hi)])
for k,r in d.stock.items():
 if 'skill' in k.lower() and r[:4]==b'GMD\x00':
  print(k,[(i,s) for i,s in enumerate(r[-f.u(r,32):].split(b'\0'))if s in (b'Poison',b'Handicraft',b'Sharpness',b'Normal Up',b'Status',b'Constitution',b'Free Meal',b'Eating',b'Current Res',b'Stamina',b'Expert',b'Gluttony',b'Ammo Saver',b'Affinity',b'Attack',b'Evasion',b'Potential',b'Venom',b'Mushroomancer',b'Health')])
for k in (786,787,821,822,869,1398):print(k,d.existing('armorSeriesData')[k][103:113].hex(), len([b for b in d.existing('armorProcessA00') if f.h(b)==k]))
for k in [1,2,6,7,10]:
 a=d.stock[f'weapon{k:02}MsgData_eng'];a=[s.decode()for s in a[-f.u(a,32):].split(b'\0')][::6]
 print(k,[(i,s)for i,s in enumerate(a)if any(w in s.lower()for w in ['ludro','poison','toxic','venom','revolv','hydro','royal','droth','sting','assass','pistol','cobra','drome','drown','sponge','hypno','spit','sword','wyvern blade'])][:25])
for q in [11246,11278,11263,11156]:
 rows=quest(q);b=next(b for n,t,b in rows if n.startswith('loc/quest/questData/'))
 print(q,b[16:49].hex(),b[100:113].hex(),b[165:168].hex(),b[204:224].hex(),b[367:].hex(),rows[0][2].hex())
