from ai import *
from find import msg
import armor
for a,tpl,m in armor.kit():
 try:armor.ludroth.create(a,tpl,m)
 except Exception as e:
  import traceback
  cf=list(cafe_arc(CAFE/a))
  print(a,traceback.extract_tb(e.__traceback__)[-1].line,end=' ')
  b=armor.ludroth.one(cf,MRL);names=mod.parse(equip.le(armor.ludroth.one(cf,MOD)))['material_names']
  print(names,struct.unpack_from('>I',b,8)[0])
for num,gu1 in [(55,'em045_00'),(60,'em037_00')]:
 u=hunt.cafe(one(num,'em_cmd00'));g=emc.parse(one(gu1,'cmdtbl'))[1]
 for k,j in ([(0,1),(13,0)]if num==55 else [(0,0),(1,43)]):
  s=g[k][j]
  for x in re.finditer(b'\x92\x01(.)',s,re.S):print(num,k,j,x.start(),s[x.start():x.start()+19].hex())
 if num==55:print('steel',u[8][0].hex(),g[8][0].hex())
d=tables();a=d.text[0]
for k in ['Lsword','Sword','Hammer','Lance','Lsword2','Axe','Gunlance','WSword','Bow','Pipe','Lbg','Hbg']:
 print(k,[(i,n)for i,n in enumerate(a[k])if re.search('hidden|uragaan|gigas|gigan|gigga|jade|viridi|midnight|lucent|green|narg|gigant|great g|grong|crimsonwall|gigav|gigaf|gigad|crusher|wilting|roaring|maul|shadow|eclipse|dios',n,re.I)or re.search('uragaan|green narg',a[k+'_Exp'][i],re.I)])
