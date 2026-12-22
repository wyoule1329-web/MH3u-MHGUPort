from gearinfo import *
for k,i in [('Lsword',19),('WSword',62),('Helm',313),('Body',317),('ItemDetail',934)]:
 print([(n,len(r),r[i] if len(r)>i else '') for n,r in f.items() if n.startswith(k)])
b=Path('scratch/3u.elf').read_bytes()
for o in range(0xf2a400,0xf34c00,4):
 v=struct.unpack_from('>12H',b,o)
 if not v[0] in [934,935,936,937,1292,1520] or not 0<v[1]<10:continue
 if max(v[1:8:2])>12 or (prev:=struct.unpack_from('>H',b,o-12)[0]) not in [12,13,14,19,20,21,23,24,61,62,63,45,59,76]:continue
 print(hex(o),prev,*v[:8])
d=getgu()
print('gmd',gmd(d['weapon00MsgData_eng'])[114:120])
for k in ['armorSeriesData','itemData']:
 print(k,tbl['table\\'+k][-1][3])
print('3u',[(i,f['Item00'][i]) for i in (929,918,914,933,1518)])
print('g',[(i,gmd(d['itemData_eng'])[i*2]) for i in [331,333,402,1106,1119,1122,1124,1129,1132,1126,1135,2354]])
for k in ['weapon00BaseData','weapon00LevelData','armorSeriesData','armorProcessA00']:
 print(k,[(len(y),y.hex()[:64]) for y in max(tbl['table\\'+k])[-1][:2]])
