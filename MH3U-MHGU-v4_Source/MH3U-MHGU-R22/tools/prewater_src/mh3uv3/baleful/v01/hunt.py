from materials import *
from mod import vs,gs,ext,quest,arc,gmd
LANG=[
 ('Static in the Tundra','Something flashed in the dark.\nA yellow Gigginox turned red,\nand the sac it left behind\ncrackled like lightning.\nWatch your step in there!', 'Hunt a Baleful Gigginox',"Wound Baleful Gigginox's head"),
 ('Éclairs dans la Toundra','Un Gigginox jaune tourne au\nrouge ! Évitez les poches\nélectriques dans la grotte.','Chasser un Gigginox foudroyant','Blesser la tête du monstre'),
 ('Gewitter in der Tundra','Der gelbe Gigginox wird rot!\nVorsicht vor den elektrischen\nSäcken in der Höhle.','Jage einen Unheils-Gigginox.','Verwunde den Kopf.'),
 ('Lampi nella Tundra','Il Gigginox giallo diventa\nrosso! Evita le sacche\nelettriche nella grotta.','Caccia un Gigginox funesto','Feriscigli la testa'),
 ('Rayos en la Tundra','¡El Gigginox amarillo se vuelve\nrojo! Esquiva los sacos\neléctricos en la cueva.','Caza un Gigginox Aterrador','Hiere la cabeza del monstruo'),
 ('凍土的閃電','黃色的電怪龍變紅了！\n小心洞穴裡放電的囊。','狩獵１頭電怪龍','破壞電怪龍的頭部'),
 ('冻土的闪电','黄色的电怪龙变红了！\n小心洞穴里放电的囊。','狩猎１头电怪龙','破坏电怪龙的头部')]
def make():
 assert all(f not in vs and f not in gs for f in [ext(11163),quest(11163),'arc/enemy/em003_13.arc'])
 template=(src/qpath).read_bytes()
 assert hx(template)=='4d416cb194f45f3e4a7f160cbd64fef94dbf10521de2caffcde6cf8a8b717767'
 rows=[]
 for i,(k,t,d) in enumerate(read(template)[1]):
  k=k.replace('11162','11163').replace('rem_giggi','rem_balen')
  d=d.replace(b'11162',b'11163').replace(b'rem_giggi',b'rem_balen')
  if i==1:d=arc(11159)[1][2]
  if i in (4,8):
   options=[(PIEL,1,24),(TALON,1,16),(HIDE,1,14),(SAC,1,12),(MAW,1,7),(EXTRACT,2,8),(PIEL,2,6),(TALON,2,5),(CLAW,2,8)] if i==4 else [(MAW,1,42),(SAC,1,23),(CLAW,1,20),(PIEL,1,15)]
   assert d[9]==len(options) and sum(x[2]for x in options)==100
   d=d[:24]+b''.join(pack('<HBB',*r)for r in options)+d[24+len(options)*4:]
  if 12<=i<=18:
   msg=gmd(d)
   msg[0],msg[2],msg[4],msg[6]=LANG[i-12]
   msg[2]=msg[2].replace('\n','\r\n')
   s=b''.join(x.encode()+bytes(1) for x in msg)
   d=d[:32]+pack('<I',len(s))+d[36:58]+s
   assert gmd(d)==msg
  if i==19:
   d=bytearray(d)
   assert d[18]==12 and d[214]==250 and all(up('<H',d,p)==(3,)for p in (32,42,100))
   wr('<I',d,12,11163);d[214]=251;d=bytes(d)
  if i>=11:emit('romfs/nativeNX/'+k.replace(chr(92),'/')+{11:'.qdl',19:'.ext'}.get(i,'.gmd'),d)
  rows.append((k,t,d))
 save(qpath.replace('11162','11163'),rows)
if __name__=='__main__':make()
