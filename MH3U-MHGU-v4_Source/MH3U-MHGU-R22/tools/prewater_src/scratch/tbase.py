from table3 import *
d=getgu()
for n in ['itemData','armorSeriesData','weapon00MsgData']:
 names=gmd(d[n+'_eng']);print(n,len(names),len(recs(d,n)),[(i,v) for i,v in enumerate(names) if ('Narga' in v and len(v)<23 or 'Hidden' in v and n.startswith('we'))][:25])
for k in ['weapon00MsgData','armorSeriesData','itemData']:
 print(k,len(texts[k]),max(texts[k])[:3],max(texts[k])[3][:4])
for i in range(15):
 k='weapon%02d'%i
 if k+'MsgData_eng' not in d:continue
 a=gmd(d[k+'MsgData_eng'])
 print(i,len(a),[(j,x) for j,x in enumerate(a) if len(x)<25 and ('Hidden ' in x or 'Night' in x)][:6])
