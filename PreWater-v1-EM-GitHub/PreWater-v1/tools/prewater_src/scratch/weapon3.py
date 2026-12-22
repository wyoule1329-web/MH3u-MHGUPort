from table3 import *
import re,json
rom=list(json.load(open('sources/3.index.json')))
d=getgu()
allnames=rom+z.namelist()
wp={}
for n,t,b in arc(gu('loc/arc/resident.arc')):
 if '/pwl/' in n:wp[n.split('/')[-1]]=b
def weapon(i):
 k=f'weapon{i:02d}'
 m={h(r,4) for r in recs(d,k+'BaseData')}
 for f in db:
  for tag,b in sections(read('mhgu_de/'+f+'.bin')):
   if tag=='TBLA':
    for name,_,rows in tables(b):
     if name.endswith(k+'BaseData'):m|={h(r,4) for r in rows}
 j=next(j//6 for j,x in enumerate(gmd(d[k+'MsgData_eng'])) if x.startswith('Hidden '))
 orig=h(recs(d,k+'BaseData')[j],4)
 occupied={int(a[1]) for n in allnames if (a:=re.search(r'arc/weapon/w%02d/(\d{3}).arc'%i,n))}
 avail=sorted(set(range(1,max(m)))-m-occupied)
 b=wp['pl_w%02d'%i]
 print(i,orig,len(b),u(b,4),[k for k in avail if b[8+16*k:24+16*k]==b[8+16*orig:24+16*orig]][:5])
if __name__=='__main__':
 for i in (0,1,3,4,6,7,8,9,10,11,12):weapon(i)
