from go import *
def table(d):
 for off in range(16,16+16*int.from_bytes(d[8:12],'big'),16):
  mid,num,pos=struct.unpack_from('>3I',d,off)
  if mid==5:
   for i in range(num-1):yield struct.unpack_from('>4I',d,pos+16*i)
for em in [48,78,39,29,21,31,1]:
 rows={t:b for n,t,b in cafe_arc(CAFE/f'arc/enemy/em{em:03}.arc') if t in (0x3bfedd61,0x2e897056)}
 print(em)
 for t,b in rows.items():
  if t==0x3bfedd61:
   for a,c,x,y in table(b):
    pts=np.frombuffer(b,'>f4',(c>>16)*4,x).reshape(-1,4)[:,:3].astype(float)
    if a in (1,2,4,6):print(a,len(pts),pts[:2].round().astype(int).tolist())
  else:print([(a,c) for a,c,x,y in table(b)])
