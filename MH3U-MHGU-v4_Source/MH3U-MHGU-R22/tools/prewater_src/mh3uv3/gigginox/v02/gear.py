from spec import *
from basegear import save
from serialize import block,pack
from struct import pack_into as put
slots={1:64,3:57,6:37,7:50,11:61,12:29}
PIEL,HIDE,TALON,MAW,GLAND,EXTRACT,SCRAP=range(3304,3311)
def latest(k):
 i,n,f,h,d=db[k][-1];return i+n,h
def mat(req):
 assert len(req)==len(set(x for x,y in req))==4
 return b''.join(pk('<HBB',item,ct,2 if j==0 else 0) for j,(item,ct) in enumerate(req))+pk('<8H',0,0,SCRAP,2,0,0,0,0)
def make():
 tr=[];tx=[]
 def table(k,payload):
  name='table\\'+k;i,h=latest(name)
  assert len(payload)%up('<H',h,26)[0]==0
  tr.append((name,i,h,bytes(payload)))
  return i
 def strings(k,values):
  i,_=latest('GMD/'+k)
  tx.append((k,i,None,[s.replace('\r\n','\n').replace('\n','\r\n') for s in values]*7))
  return i
 itms=[];text=[]
 for j,(id3,icon,price) in enumerate(zip([617,619,622,625,628,1069,None],[11,11,10,13,29,22,49],[4210,3000,4600,6100,5000,600,30])):
  d=bytearray(dict(parts('table\\itemData'))[3299 if j==6 else 3293]);num=3304+j
  put('<I',d,0,num);put('<H',d,7,num+1)
  if id3:
   d[17]=cafe[0x1178+id3*20+5];text.extend((msgs['Item00'][id3],msgs['ItemDetail'][id3]))
  else:
   d[17]=5;text+=['Gigginox Scrap+','Remnants of a Gigginox hide.\nHandle with care.']
  d[16]=icon;put('<II',d,19,price,10*price)
  itms.append(d)
 assert table('itemData',b''.join(itms))==3304 and strings('itemData',text)==6608
 print(text[::2])
 armor=[];text=[]
 for j in (0,1):
  d=bytearray(dict(parts('table\\armorSeriesData'))[1412+j]);put('<IH',d,0,1416+j,1416+j);put('<H',d,11,563+j)
  put('<I',d,17,8400);put('<5b',d,23,-4,1,2,2,-1)
  d[28:103]=bytes(75)
  for part in range(5):
   for h,(skill,pts) in enumerate([(33,3),(1,2),(78,2),(20,-2)]):put('<Hb',d,28+15*part+3*h,skill,pts)
  d[103]=8;d[106]=110 if not j else 66
  armor.append(d)
  art=[('Helm',259),('Body',263),('Arm',256),('Waist',260),('Leg',262)]
  text.extend(msgs[k][i+j]for k,i in art);text.extend(msgs[k+'_Exp'][i+j]for k,i in art)
 assert table('armorSeriesData',b''.join(armor))==1416 and strings('armorSeriesData',text)==14160
 print(text[:5],text[10:15])
 for i,req in enumerate([[(PIEL,3),(MAW,1),(TALON,2),(HIDE,2)],[(PIEL,4),(HIDE,2),(GLAND,2),(EXTRACT,3)],[(TALON,3),(HIDE,2),(PIEL,3),(EXTRACT,2)],[(HIDE,3),(GLAND,2),(PIEL,3),(MAW,1)],[(PIEL,3),(TALON,2),(GLAND,1),(HIDE,2)]]):
  table(f'armorCreateA{i:02}',pk('<HH',1416,1417)+bytes(6)+mat(req))
 ups=[]
 for _,d in list(parts('table\\armorProcessA00'))[-5:]:
  x=bytearray(d);put('<HH',x,0,1416,1417);put('<HB',x,13,PIEL+len(ups),1);ups.append(x)
 table('armorProcessA00',b''.join(ups))
 for n,(key,ofs,ix) in wpbase.items():
  model=cafe[ofs+ix*(100 if n==6 else 28)]
  assert model=={1:36,3:41,6:23,7:34,11:39,12:5}[n]
  nn=f'{n:02}';b,l,m=['weapon'+nn+s+'Data' for s in ('Base','Level','Msg')]
  no=latest('table\\'+b)[0];lid=latest('table\\'+l)[0];assert no==latest('table\\'+m)[0]<256
  old,x=list(parts('table\\'+b))[-1];x=bytearray(x)
  assert x[9:11]==b'\x01\x00'
  put('<IH',x,0,no,slots[n]);x[11]=8;put('<I',x,12,76000)
  seq=max(up('<H',d,t-14)[0] for _,cnt,_,_,d in db['table\\'+b] for t in range(len(d)//cnt,len(d)+1,len(d)//cnt))+1
  x[-14:]=pk('<H',seq)+bytes(12)
  y=next(bytearray(d)for _,d in parts('table\\'+l)if d[4]==old)
  put('<IBB',y,0,lid,no,1)
  if n!=6:
   x[17]=6
   if n==11:x[18]=0;put('<H',y,14,0)
   atk,elem={1:(275,34),3:(280,28),7:(285,31),11:(270,22),12:(280,32)}[n]
   put('<HBBH',y,8,atk,0,10,elem)
  else:put('<H',y,6,280)
  table(b,x);table(l,y);table(m,pk('<I',no))
  req=[(TALON,3 if n in (1,7,11) else 2),(PIEL,4),(GLAND,2),(MAW,1) if n in(3,6,12) else (HIDE,3)]
  table('weaponCreateW'+nn,pk('<HHH',1,no,0)+mat(req))
  table('weaponProcessW'+nn,pk('<HH',no,1)+bytes(28))
  name=msgs[key][ix];desc=msgs[key+'_Exp'][ix]
  assert strings(m,[name,desc]*3)==no*6
  print(name,no,lid,slots[n])
 assert strings('monsterName',['Gigginox'])==300
 assert strings('HN_MonsterListMsg',[msgs['HNote'][44]])==266
 src=v('mhgu_de/tundra.bin')
 out=pack(src,[('TBLA',block(tr)),('TXTA',block(tx,True))])
 assert size+len(out)-len(src)<0x1c0000
 assert list(sections(out))[:-2]==list(sections(src))
 save('mhgu_de/tundra.bin',out);print('remaining pool',0x1c0000-size-len(out)+len(src))
if __name__=='__main__':make()
