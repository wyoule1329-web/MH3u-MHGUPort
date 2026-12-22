from table3 import *
import build
def cafe(lang='eng'):
 for path,t,b in build.cafe_arc(Path('scratch/3u/arc/ID/ID_res_%s.arc'%lang)):
  if b[:4]==b'\0DMG':
   n,_,size=struct.unpack_from('>3I',b,24)
   yield path.split('/')[-1].removesuffix('_'+lang),[s.decode('utf8','replace') for s in b[-size:].split(b'\0')[:n]]
f=dict(cafe())
if __name__=='__main__':
 for k,v in f.items():
  res=[(j,s) for j,s in enumerate(v) if any(t in s for t in ('Eclipse','Asterism','Lambent','Silhouette'))]
  if res:print(k,res[:2])
 d=getgu()
 for k in ['itemData','armorSeriesData','armorCreateA00','armorProcessA00']:
  r=recs(d,k)
  print(k,len(r),next(b for b in r if h(b)==(1119 if k=='itemData' else 869)).hex())
 for i in [0,1,3,4,6,7,8,9,10,11,12]:
  k='weapon%02d'%i
  ns=gmd(d[k+'MsgData_eng'])
  sid=next(j//6 for j,x in enumerate(ns) if x.startswith('Hidden '))
  def count(k):return max(b+l for b,l,*_ in tbl['table\\'+k])
  print(i,count(k+'BaseData'),sid,ns[6*sid],recs(d,k+'BaseData')[sid].hex())
