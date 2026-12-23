from find import *
d=tables();elf=ELF.read_bytes();a=d.text[0]
for k,names in a.items():
 if 'skill' in k.lower():print(k,[(i,names[i]) for i in (35,59,10,79,52,21,107,17,30,31,23) if i<len(names) and len(names[i])<24])
print([(i,t)for i,t in enumerate(msg(d.stock['skillTypeData_eng'])[::2])if i<125])
for i in (910,911,869,870):print(i,d.existing('armorSeriesData')[i].hex())
for i in [737,739,741,743,927,929,931,933]:print(i,elf[0xeef4d8+20*i:0xeef4d8+20*i+20].hex())
for q in [11268,11216,11470,11221,11235]:
 r=quest(q);b=r[-1][2]
 print(q,[(n.split('/')[-1],len(b)) for n,t,b in r if 'boss' in n or 'zako' in n or 'supp' in n],b[18:33].hex(),b[100:113].hex(),b[165:168].hex())
for a in [0x28944,0x28bd4,0x2950c]:dis(a-8,20)
for a in (0x17ab00,0x17a000,0x17ca00,0x17cb00,0x17c900,0x17d060):dis(a,40)
