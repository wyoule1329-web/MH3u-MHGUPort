from info import *
import equip,venom,journal,workshop,json
prior=zipfile.ZipFile('CampReturns-V5.zip')
def live(n):return prior.read(ROOT+n) if ROOT+n in prior.NameToInfo else v4(n)
class Latest(workshop.Merge):
 def read(self,n):return live(n[len(ROOT):])
def tables():return f.Data(Latest(),gu,CAFE)
def scan():
 d=tables();texts=d.text[0]
 for k in ['Monster','Item00','Helm','Body','Arm','Waist','Leg','Sword','Hammer','Lance','Lsword','Lsword2','Gunlance','WSword','Axe','Bow','Pipe']:
  print(k,[(i,x)for i,x in enumerate(texts[k]) if any(s in x.lower() for s in ('narga','uragaan','uraga','narg','green n','steel u','g. n','s. u','gnarg','surag','gigginox','g. narc','g. nar','g.nar','s.ura','g. narg','duram','barioth'))][:45])
 print(d.pool, len(live(f.TUNDRA)),d.limits['itemData'],d.limits['monsterName'],d.limits['HN_MonsterListMsg'])
 print([x for x in Latest().namelist() if 'em037_' in x or 'em019_'in x])
 print([x[0]for x in quest(11268)])
if __name__=='__main__':scan()
STEEL,GREEN=11293,11294
FAMILIES={STEEL:(55,45,293,42),GREEN:(60,37,294,43)}
ID3=[737,739,741,743,927,929,931,933]
SH,CX,JW,SC,GN,DP,RZ,FN=range(3276,3284)
SWAPS={45:{1049:SH,1052:CX,1054:JW,1056:SC},37:{1119:GN,1122:DP,1128:RZ,1129:RZ,1131:FN,1132:FN}}
POOL=0x190000
