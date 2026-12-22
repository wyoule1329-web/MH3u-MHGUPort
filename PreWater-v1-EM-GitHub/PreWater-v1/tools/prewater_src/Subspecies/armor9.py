from n9 import *
RUST,SAND=11251,11252
NEW={RUST:(73,55,295,44),SAND:(53,42,296,45)}
RS,RP,RT,BC,BF,BT,BL,BI=ID9=range(3284,3292)
ID3=[955,956,958,690,692,694,696,698]
SWAPS[55]={1095:RS,1096:RS,1097:RP,1098:RP,1101:RT,1102:RT}
SWAPS[42]={1144:BC,1145:BC,1146:BF,1147:BF,1148:BT,1149:BT,1150:BI,1151:BI,1153:BL,1154:BL}
POOL=0x1c0000
armor.sets=[(139,555),(140,556),(135,557),(136,558)]
armor.LINES=[
(0,1,125,'Lsword',93,33,116,27),
(2,0,6,'Hammer',73,38,116,7),
(3,0,32,'Lance',51,47,101,154),(3,1,116,'Lance',26,49,102,154),
(6,0,17,'Lbg',79,36,152,122),(6,1,10,'Lbg',47,28,153,122),
(7,0,3,'Lsword2',72,42,106,6),
(8,1,102,'Axe',41,22,92,16),
(10,1,10,'Bow',65,15,94,2)]
import mats9
armor.ludroth=mats9
if __name__=='__main__':
 import traceback
 d=data();elf=ELF.read_bytes()
 print('armor existing',[(i,f.h(v,11))for i,v in enumerate(d.existing('armorSeriesData'))if f.h(v,11)in range(555,559)])
 for k,j,src,bank,num,cid,model,tpl in armor.LINES[:]:
  armor.LINES=[(k,j,src,bank,num,cid,model,tpl)]
  print(k,model,[i for i,v in enumerate(d.existing(f'weapon{k:02}BaseData'))if f.h(v,4)==model],end=' ')
  try:print([(n,len(b))for n,b in armor.weapons()])
  except Exception as e:traceback.print_exc(limit=4)
 for n,b in armor.outfit():print(n,len(b))
