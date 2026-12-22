from pathlib import Path
a=Path('Subspecies/forge6.py').read_text().replace('from state','from armor9').replace('2331,2354','2344,2362')
a=a[:a.index('REC=')]+'''REC=[
[[(RS,3),(RP,3),(1104,2),(331,2)],[(RP,3),(RS,4),(1100,2),(1105,1)],[(RS,3),(RP,2),(RT,1),(328,3)],[(RT,2),(RS,3),(RP,2),(417,2)],[(RP,3),(RS,2),(1100,1),(330,4)]],
[[(BI,2),(BC,3),(BF,2),(402,2)],[(BF,3),(BC,3),(BL,1),(1152,1)],[(BT,2),(BI,1),(BC,3),(415,3)],[(BL,1),(BF,3),(BT,2),(401,3)],[(BC,3),(BT,2),(BF,2),(1152,2)]]]
'''+a[a.index('def drops'):]
a=a.replace('SH','RS').replace('1049,1052,1054,1056,1119,1122,1129,1132','1096,1098,1102,1145,1147,1149,1154,1151').replace('293,','295,').replace('(55,60)','(73,53)').replace('1404','1408').replace('273,277,270,274,276','307,311,304,308,310').replace('+38*j','-42*j').replace('910,869','970,912').replace('15200,12500','16400,14800')
a=a[:a.index('259,[[')]+r"""261,[['Its massive tail digs into the sand.\r\nAvoid the muddy shock of its blows\r\nand attack the hump when it falls.', 'This swift desert flier kicks up\r\nwhirling columns of sand. Watch\r\nfor a diving attack from the wind.']]*7)
"""+a[a.index('def armorrows'):]
a=a.replace('35:85,','11:18,114:39,118:102,57:67,32:83,27:9,35:85,').replace('# Swimming has no GU equivalent.', '# GU has no Free Element skill. Use Blunt on the melee set.').replace('[RS,CX,SC,JW,1058,1059] if not j else [GN,DP,FN,RZ,1134,1135]','[RS,RP,RT,1100,1106] if not j else [BC,BF,BT,BL,BI]').replace('len(steps)==12','len(steps)==10')
a=a[:a.index('rec,up=')]+'''rec,up=([[(RS,4),(RP,4),(RT,1),(328,3)],[(RP,3),(RT,2),(1100,3),(1106,1)]],
           [[(BC,4),(BF,3),(BT,2),(BI,2)],[(BT,3),(BL,2),(BF,3),(BI,3)]])[j]
   '''+a[a.index('create.append'):]
a=a.replace('285,255','305,270').replace('last*40','last*35').replace('assert affinity==(30 if j else -10)','assert affinity in (0,20)').replace('30*j,0 if j else (24 if last else 22)','0,0').replace('assert element==1-j','if power>=128:element=power=0\n     if k==8:b[18]=2').replace('buildgear6','buildgear9').replace('d=tables()','d=data()').replace('old=live','old=base')
Path('Subspecies/forge9.py').write_text(a)
