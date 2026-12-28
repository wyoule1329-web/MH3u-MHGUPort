from basegear import *
from title import titles,targets
from hooks import qid
from drops import P as PIEL,H,T,M,G,E
lines=[
 ('Tundra Scout','The cave walls are moving!\nI saw teeth at both ends.\nIf you go after that Gigginox,\nbring Antidotes and remember\nto look up.',"Wound Gigginox's head"),
 ('Éclaireur','Les murs de la grotte bougent !\nPrenez des antidotes et gardez\nun œil sur le plafond.',"Blesser la tête du Gigginox"),
 ('Späher','Die Höhle lebt! Nimm Gegengift\nmit und behalte die Decke\nim Auge.',"Verwunde den Kopf des Gigginox."),
 ('Esploratore','Le pareti si muovono!\nPorta degli antidoti e tieni\nd’occhio il soffitto.',"Feriscigli la testa"),
 ('Explorador','¡Las paredes se mueven!\nLleva antídotos y vigila\nel techo de la cueva.',"Hiere la cabeza del Gigginox"),
 ('凍土的斥候','洞窟的牆壁在動！\n帶上解毒藥，小心頭頂！','破壞毒怪龍的頭部'),
 ('冻土的斥候','洞窟的墙壁在动！\n带上解毒药，小心头顶！','破坏毒怪龙的头部')]
def make():
 assert ext(qid) not in vs and ext(qid)not in gs
 rows=[]
 def rename(k):return k.replace('11159',str(qid)).replace('rem_130670','rem_giggi1').replace('rem_230172','rem_giggi2')
 for i,(k,t,d) in enumerate(arc(11159)):
  k=rename(k)
  if i in (4,8):
   roll=[(PIEL,1,24),(T,1,16),(H,1,15),(G,1,12),(M,1,7),(E,2,10),(PIEL,2,7),(T,2,5),(G,2,4)] if i==4 else [(M,1,42),(G,1,23),(H,1,20),(PIEL,1,15)]
   assert d[9]==len(roll) and sum(x[2]for x in roll)==100
   d=d[:24]+b''.join(pk('<HBB',*r)for r in roll)+d[24+len(roll)*4:]
  if i==11:
   d=rename(d.decode('latin1')).encode('latin1');assert len(d)==308
   save(k.replace(chr(92),'/')+'.qdl',d)
  if 12<=i<=18:
   j=i-12;old=gmd(d);client,brief,sub=lines[j]
   old[0]=(titles+['潛行的劇毒','潜行的剧毒'])[j];old[1]=client;old[2]=brief.replace('\n','\r\n')
   old[4]=(targets+['狩獵１頭毒怪龍','狩猎１头毒怪龙'])[j];old[6]=sub
   blob=b''.join(x.encode()+bytes(1)for x in old)
   d=d[:32]+pk('<I',len(blob))+d[36:58].replace(b'11159',b'11162')+blob
   assert gmd(d)==old
   save(k.replace(chr(92),'/')+'.gmd',d)
  if i==19:
   d=bytearray(d.replace(b'11159',b'11162'));d[12:16]=pk('<I',qid)
   assert d[18]==12 and d[41]==8
   for j in (32,42,100):
    assert up('<H',d,j)[0]==67
    d[j:j+2]=pk('<H',3)
   assert d[100:111]==g(ext(11208))[100:111]
   d[214]=250
   d=bytes(d);save(ext(qid),d)
  rows.append((k,t,d))
 savearc(quest(qid),rows)
 print('quest',qid,gmd(rows[12][2])[0])
if __name__=='__main__':make()
