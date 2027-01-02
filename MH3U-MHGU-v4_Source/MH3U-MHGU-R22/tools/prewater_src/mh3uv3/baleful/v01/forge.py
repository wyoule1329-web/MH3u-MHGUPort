from spec import msgs,wpbase,cafe,db,size,vs,v,g,read
from materials import *
import serialize as sr
from catalog import tables,sections
WEAPONS={6:(43,38),7:(82,52),11:(85,62),12:(59,31)}
armkeys=[('Helm',261),('Body',265),('Arm',258),('Waist',262),('Leg',264)]
def mat(req):
 assert len(req)==len(set(i for i,n in req))==4
 return b''.join(pack('<HBB',item,count,2 if j==0 else 0) for j,(item,count) in enumerate(req))+pack('<8H',0,0,SCRAP,2,0,0,0,0)
def forge():
 raw=(src/namespath).read_bytes()
 assert hx(raw)=='1c351f83a2da14a87f4123422fceb813b7070a68fd0b24e569c9f4465513c404'
 latest={k:(ix,n,h,d)for k,ix,n,h,d in tables(raw)}
 add={}
 def append(key,rec):add.setdefault('table\\'+key,[]).append(bytes(rec))
 def text(key,strings):add['GMD/'+key]=strings
 def get(k,i=0):
  a,n,h,d=latest['table\\'+k];w=len(d)//n
  assert i<n
  return bytearray(d[i*w:(i+1)*w])
 def nxt(k):
  a,n,*_=latest['table\\'+k];return a+n
 items=[]
 for j,(source,template,price) in enumerate([(629,1,2900),(630,0,4500),(631,2,3060),(632,2,4880),(None,6,30)]):
  d=get('itemData',template)
  wr('<I',d,0,HIDE+j);wr('<H',d,7,HIDE+j+1)
  if source:
   d[17]=cafe[0x1178+source*20+5]
   items.extend([msgs['Item00'][source],msgs['ItemDetail'][source]])
   if j%2==0:d[5]=5
  else:
   items+=['B.Giggi Scrap+','A charged scrap of Baleful\r\nGigginox hide.']
   d[17]=3
  wr('<II',d,19,price,10*price)
  append('itemData',d)
 assert nxt('itemData')==3311
 text('itemData',items)
 armor=[]
 for j in range(2):
  d=get('armorSeriesData',j)
  wr('<IH',d,0,1418+j,1418+j);wr('<H',d,11,565+j)
  wr('<I',d,17,9000)
  wr('<5b',d,23,*[(0,-6,4,2,-1),(1,-5,5,3,0)][j])
  for part in range(5):
   for i,(k,points) in enumerate([(29,3),(2,2),(78,2),(20,-2)]):
    wr('<Hb',d,28+part*15+i*3,k,points)
  append('armorSeriesData',d)
  armor.extend(msgs[k][a+j]for k,a in armkeys)
  armor.extend(msgs[k+'_Exp'][a+j]for k,a in armkeys)
 text('armorSeriesData',armor)
 for j,req in enumerate([[(PIEL,3),(MAW,1),(TALON,2),(HIDE,2)],[(PIEL,4),(HIDE,2),(SAC,2),(EXTRACT,3)],[(TALON,3),(CLAW,2),(PIEL,3),(EXTRACT,2)],[(HIDE,3),(SAC,2),(PIEL,3),(MAW,1)],[(PIEL,3),(TALON,2),(SAC,1),(CLAW,2)]]):
  append(f'armorCreateA{j:02}',pack('<HH',1418,1419)+bytes(6)+mat(req))
 for i,part in enumerate([PIEL,HIDE,TALON,CLAW,SAC,MAW]):
  d=get('armorProcessA00',i);wr('<HH',d,0,1418,1419);wr('<H',d,13,part)
  append('armorProcessA00',d)
 resident={k.split('\\')[-1]:d for k,t,d in read(g('loc/arc/resident.arc'))[1]}
 for n,(ix,model) in WEAPONS.items():
  key,ofs,_=wpbase[n]
  assert cafe[ofs+ix*(100 if n==6 else 28)]=={6:26,7:39,11:8,12:16}[n]
  b,l,m=['weapon%02d'%n+s+'Data'for s in ['Base','Level','Msg']]
  x=get(b);y=get(l)
  assert model not in resident[b][12::len(x)]
  assert all(model not in block[4::len(x)]for _,cnt,_,_,block in db['table\\'+b])
  no=nxt(b);assert no==nxt(m)<256 and x[9:11]==bytes([1,0])
  wr('<IH',x,0,no,model);wr('<I',x,12,78000)
  wr('<H',x,len(x)-14,up('<H',x,len(x)-14)[0]+1)
  if n==6:
   # Corresponding GU Thunder Lycan ammunition and shot properties.
   ref=resident[l];last=next(p for p in range(len(ref)-100,7,-100)if ref[p+4]==82)
   y[8:]=ref[last+8:last+100];wr('<H',y,6,275)
  else:
   x[17]=3
   wr('<HBBH',y,8,*{7:(285,0,10,34),11:(265,0,10,26),12:(280,0,10,36)}[n])
  wr('<IBB',y,0,nxt(l),no,1)
  append(b,x);append(l,y);append(m,pack('<I',no))
  req=[(TALON,3),(PIEL,4),(SAC,2),{6:(MAW,1),7:(HIDE,3),11:(CLAW,3),12:(MAW,1)}[n]]
  append('weaponCreateW%02d'%n,pack('<HHH',1,no,0)+mat(req))
  append('weaponProcessW%02d'%n,pack('<HH',no,1)+bytes(28))
  text(m,[msgs[key][ix],msgs[key+'_Exp'][ix]]*3)
  print(msgs[key][ix],n,no,model)
 text('monsterName',['Baleful Gigginox'])
 text('HN_MonsterListMsg',[msgs['HNote'][45]])
 # Expand only the last tables. Keep all preceding sections verbatim.
 sec=list(sections(raw));assert sec[-2][0]=='TBLA' and sec[-1][0]=='TXTA'
 empty=raw[:6]+bytes(2)+raw[8:32]
 extra=[]
 for tag,chunk in sec[-2:]:
  rows=[]
  for k,ix,n,h,d in tables(sr.pack(empty,[(tag,chunk)])):
   if tag=='TXTA':
    new=add.pop(k,[])
    vals=[x for i in range(7)for x in d[i*n:(i+1)*n]+new]
    rows.append((k[4:],ix,None,vals))
   else:rows.append((k,ix,h,d+b''.join(add.pop(k,[]))))
  extra.append((tag,sr.block(rows,tag=='TXTA')))
 assert not add
 result=sr.pack(empty,sec[:-2]+extra)
 assert list(sections(result))[:-2]==sec[:-2]
 total=size-len(v('mhgu_de/tundra.bin'))+len(result)
 print('Data pool headroom',0x1c0000-total)
 assert total+16<0x1c0000
 emit(namespath,result)
if __name__=='__main__':forge()
