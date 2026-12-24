from gearinfo import *
from info import *
from serialize import block,pack
from struct import pack_into as put
from actor import save
from cafe_tables import rodata,txt
def latest(k):
 i,n,f,h,d=db[k][-1];return i+n,h
def original(k):
 return dict(parts('table\\'+k,'dahren_mohran'))
sources={1:('Sword',117,0x52c99),2:('Hammer',21,0x53c05),4:('Hbg',66,0x4be99),7:('Lsword2',42,0x54ac9),8:('Axe',86,0x5575d),9:('Gunlance',96,0x563d5),10:('Bow',96,0x4e289)}
def make():
 cafe=dict(rodata())[0x1010a000]
 msgs={k.split(chr(92))[-1][:-4]:txt(d)for k,t,d in w.cafe('arc/ID/ID_res_eng.arc')if d[:4]==b'\x00DMG'}
 tr=[];tx=[]
 def table(k,payload):
  name='table\\'+k;i,h=latest(name)
  tr.append((name,i,h,bytes(payload)))
  return i
 def strings(k,values):
  i,_=latest('GMD/'+k)
  tx.append((k,i,None,[s.replace('\r\n','\n').replace('\n','\r\n') for s in values]*7))
  return i
 itms=[];text=[]
 for j,(old,i) in enumerate(zip([3184,3185,3186,3187,3188,3180,3182,3190],[1354,1353,810,1355,811,801,802,None])):
  d=bytearray(original('itemData')[old]);num=3292+j;put('<I',d,0,num);put('<H',d,7,num+1)
  if i:
   d[17]=cafe[0x1178+i*20+5];text.extend((msgs['Item00'][i],msgs['ItemDetail'][i]))
  else:
   d[17]=3;text+=['Jhen Mohran Scrap+','Pieces left after forging gear\nfrom a Jhen Mohran.']
  itms.append(d)
 assert table('itemData',b''.join(itms))==3292 and strings('itemData',text)==6584
 print(text[::2])
 armor=[];text=[]
 for j in (0,1):
  d=bytearray(original('armorSeriesData')[1359+j]);put('<IH',d,0,1412+j,1412+j);put('<H',d,11,559+j)
  # Preserve dye and equipment sound fields from the host G4 pair.
  armor.append(d)
  art=[('Helm',287,0x21f98),('Body',291,0x19400),('Arm',284,0x1b728),('Waist',288,0x1d990),('Leg',290,0x1fc88)]
  assert all(cafe[off+24*j+2]==110+j and cafe[off+24*(j+2)+3]==110+j for k,i,off in art)
  text.extend(msgs[k][i+j]for k,i,off in art);text.extend(msgs[k+'_Exp'][i+j]for k,i,off in art)
 assert table('armorSeriesData',b''.join(armor))==1412 and strings('armorSeriesData',text)==14120
 print(text[:5],text[10:15])
 def mats(req):
  return b''.join(pk('<HBB',item,ct,2 if j==0 else 0) for j,(item,ct) in enumerate(req))
 scrap=pk('<8H',0,0,3299,2,0,0,0,0)
 for i,req in enumerate([[(3293,5),(3294,3),(3292,4),(3297,1)],[(3292,5),(3293,4),(3295,2),(3298,1)],[(3295,4),(3292,4),(3293,5),(331,2)],[(3293,4),(3294,2),(3292,5),(3296,1)],[(3292,4),(3295,3),(3293,5),(331,2)]]):
  table(f'armorCreateA{i:02}',pk('<HH',1412,1413)+bytes(6)+mats(req)+scrap)
 ups=[]
 for _,d in list(original('armorProcessA00').items())[-5:]:
  x=bytearray(d);put('<HH',x,0,1412,1413);put('<HB',x,13,3292+len(ups),1);ups.append(x)
 table('armorProcessA00',b''.join(ups))
 for n,model,slot in spec:
  key,i,offset=sources[n]
  assert cafe[offset+(100 if n in (4,10) else 28)*i]==model
  name=msgs[key][i];desc=msgs[key+'_Exp'][i]
  nn=f'{n:02}';b,l,m=['weapon'+nn+s+'Data' for s in ('Base','Level','Msg')]
  no=latest('table\\'+b)[0];lid=latest('table\\'+l)[0];assert no==latest('table\\'+m)[0]<256
  old,x=next((j,bytearray(r))for j,r in original(b).items() if r[11]==9)
  assert x[9]==1 and x[10]==0
  put('<IH',x,0,no,slot)
  seq=max(up('<H',d,t-14)[0] for _,cnt,_,_,d in db['table\\'+b] for t in range(len(d)//cnt,len(d)+1,len(d)//cnt))+1
  x[-14:]=pk('<H',seq)+bytes(12)
  y=next(bytearray(d)for d in original(l).values()if d[4]==old);put('<IBB',y,0,lid,no,1)
  # Use the host's sharpness indices, phials, shot type and ammunition.
  if n not in (4,10):
   atk,elem={1:(290,28),2:(300,26),7:(310,18),8:(300,27),9:(300,27)}[n]
   put('<HBBH',y,8,atk,10,10,elem)
  elif n==10:put('<H',y,6,300)
  table(b,x);table(l,y);table(m,pk('<I',no))
  req=[(3294,2+(n in (7,9))),(3292,4),(3293,5),(3295 if n in (1,2,8,9) else 3298,2 if n in (1,2,8,9) else 1)]
  table('weaponCreateW'+nn,pk('<HHH',1,no,0)+mats(req)+scrap)
  table('weaponProcessW'+nn,pk('<HH',no,1)+bytes(28))
  assert strings(m,[name,desc]*3)==no*6
  print(name,no,lid,slot)
 assert strings('monsterName',['Jhen Mohran'])==298
 from lucent import adjust
 assert strings('HN_MonsterListMsg',['An immense Elder Dragon that swims\nthrough the sands of the Great Desert.\nHunters board its rocky back to mine\nore and attack its vulnerable spots.'])==264
 # Extend the same table blocks so the loader sees one contiguous range per key.
 def append(k,d):
  idx=next(a for a,r in enumerate(tr) if r[0]=='table\\'+k)
  name,start,row,raw=tr[idx];stride=up('<H',row,26)[0]
  assert len(d)%stride==0
  tr[idx]=(name,start,row,raw+bytes(d))
  return start+len(raw)//stride
 def more(k,values):
  idx=next(a for a,r in enumerate(tx) if r[0]==k)
  name,start,row,raw=tx[idx];n=len(raw)//7
  tail=[s.replace('\r\n','\n').replace('\n','\r\n') for s in values]
  tx[idx]=(name,start,None,sum([raw[n*j:n*(j+1)]+tail for j in range(7)],[]))
  return start+n
 for j,(old,id3) in enumerate([(3184,806),(3185,804),(3187,808),(3190,None)]):
  d=bytearray(original('itemData')[old]);num=3300+j;put('<I',d,0,num);put('<H',d,7,num+1)
  if id3:
   d[17]=cafe[0x1178+id3*20+5]
   strings4=[msgs['Item00'][id3],msgs['ItemDetail'][id3]]
  else:
   d[17]=cafe[0x1178+804*20+5];strings4=['H. Jhen Scrap+','Glittering scraps from Hallowed\nJhen Mohran equipment.']
  assert append('itemData',d)==num and more('itemData',strings4)==num*2
 for j in [0,1]:
  d=bytearray(armor[j]);put('<IH',d,0,1414+j,1414+j);put('<H',d,11,561+j)
  assert append('armorSeriesData',d)==1414+j
  titles=[msgs[k][i+4+j] for k,i,off in art]
  assert more('armorSeriesData',titles+[msgs[k+'_Exp'][i+4+j] for k,i,off in art])==(1414+j)*10
  print(titles)
 scrap=pk('<8H',0,0,3303,2,0,0,0,0)
 for i,req in enumerate([[(3301,5),(3294,3),(3300,4),(3297,1)],[(3300,5),(3301,4),(3302,2),(3298,1)],[(3302,4),(3300,4),(3301,5),(331,2)],[(3301,4),(3294,2),(3300,5),(3296,1)],[(3300,4),(3302,3),(3301,5),(331,2)]]):
  append(f'armorCreateA{i:02}',pk('<HH',1414,1415)+bytes(6)+mats(req)+scrap)
 for u,material in zip(ups,[3300,3301,3294,3302,3296]):
  d=bytearray(u);put('<HH',d,0,1414,1415);put('<HB',d,13,material,1)
  append('armorProcessA00',d)
 def first(k):return next(bytearray(row[3])for row in tr if row[0]=='table\\'+k)
 for n,model,slot in hspec:
  nn=f'{n:02}';b,l,m=['weapon'+nn+s+'Data' for s in ('Base','Level','Msg')]
  x=first(b);y=first(l)
  first_id=up('<I',x)[0];level=up('<I',y)[0];sort=up('<H',x,len(x)-14)[0]
  for j,i in enumerate([119,120] if n==1 else [67],1):
   key,_,offset=sources[n];name=msgs[key][i];desc=msgs[key+'_Exp'][i]
   assert cafe[offset+(100 if n==4 else 28)*i]==model
   no=first_id+j;assert no<256 and x[11]==9
   put('<IH',x,0,no,slot);put('<H',x,len(x)-14,sort+j)
   put('<IBB',y,0,level+j,no,1)
   if n==1:put('<HBBH',y,8,300 if j==1 else 320,10,10,32 if j==1 else 26)
   else:put('<H',y,6,370)
   assert append(b,x)==no and append(l,y)==level+j and append(m,pk('<I',no))==no
   req=[(3301,5),(3300,4),(3294,2),(3302,2)] if n==1 and j==1 else [(3302,3),(3300,5),(3294,3),(3296,1)] if n==1 else [(3300,5),(3301,4),(3302,3),(3298,1)]
   append('weaponCreateW'+nn,pk('<HHH',1,no,0)+mats(req)+scrap)
   append('weaponProcessW'+nn,pk('<HH',no,1)+bytes(28))
   assert more(m,[name,desc]*3)==no*6
   print(name,no,level+j,slot)
 assert more('monsterName',['Hallowed Jhen Mohran'])==299
 assert more('HN_MonsterListMsg',[msgs['HNote'][69]])==265
 src=adjust(v('mhgu_de/tundra.bin'))
 out=pack(src,[('TBLA',block(tr)),('TXTA',block(tx,True))])
 assert size+len(out)-len(src)<0x1c0000
 assert list(sections(out))[:-2]==list(sections(src))
 save('mhgu_de/tundra.bin',out);print(len(tr),'tables',len(tx),'text tables',len(out)-len(src),'bytes')
if __name__=='__main__':make()
