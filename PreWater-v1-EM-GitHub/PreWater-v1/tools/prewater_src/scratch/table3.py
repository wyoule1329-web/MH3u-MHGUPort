import sys,struct,zipfile,collections
sys.path.insert(0,'Lucent-v3/src')
from port import ROOT,NX,arc
from pathlib import Path
z=zipfile.ZipFile('Lucent-v2/build/MH3U-Port-Lucent.zip')
def read(n):return z.read(ROOT+NX+n)
def u(b,o=0):return struct.unpack_from('<I',b,o)[0]
def h(b,o=0):return struct.unpack_from('<H',b,o)[0]
def cs(s,o):return s[o:s.index(0,o)].decode()
def gu(p):return (Path('scratch/gu/nativeNX')/p).read_bytes()
def sections(b):
 assert b[:4]==b'MH4P'
 for i in range(h(b,6)):
  tag,o,n=struct.unpack_from('<4sII',b,32+12*i)
  yield tag.decode(),b[o:o+n]
def tables(s):
 for i in range(u(s)):
  rec=struct.unpack_from('<6I2H3I',s,4+40*i)
  name=cs(s,rec[0])
  rows=[s[o:o+rec[7]] for o in range(rec[10],rec[10]+rec[9]*rec[7],rec[7])]
  yield name,rec,rows
def txt(s):
 for i in range(u(s)):
  t,base,n,o=struct.unpack_from('<4I',s,i*16+4)
  yield cs(s,t),base, [cs(s,u(s,o+4*j)) for j in range(n)]
db={n.split('/')[-1][:-4]:dict(sections(z.read(n))) for n in z.namelist() if '/mhgu_de/' in n and n.endswith('.bin')}
items={}
tbl=collections.defaultdict(list)
texts=collections.defaultdict(list)
for key,sections0 in db.items():
 if 'TBLA' in sections0:
  for n,r,rows in tables(sections0['TBLA']):tbl[n].append((r[8],r[9],key,r,rows))
 if 'TXTA' in sections0:
  for n,base,strings in txt(sections0['TXTA']):texts[n].append((base,len(strings),key,strings))
 s=sections0.get('ITEM')
 if s:
  for i in range(u(s)):
   off=4+i*36; k=h(s,off)
   items[k]=(cs(s,u(s,4+36*u(s)+8*i)),s[off:off+36],key)
if __name__=='__main__':
 print('items',len(items),min(items),max(items),[(k,v[0]) for k,v in sorted(items.items())[-10:]])
 print('ITEM extras',[(k,len(s.get('ITEM','')),len(s.get('TBLA','')),len(s.get('TXTA',''))) for k,s in db.items() if k in ['glacial_agnaktor','ivory_lagiacrus','tundra','great_baggi','jade_barroth']])
 for n,v in sorted(tbl.items()):
  b,l,k,r,rows=max(v)
  if '00' in n or 'Series' in n or '01' in n:print(n,b+l,k,r[7])
 print('texts',[(k,sum(max(v)[:2])) for k,v in texts.items() if '00' in k or 'Series' in k or 'item' in k])
def gmd(b):return [s.decode() for s in b[-u(b,32):].split(b'\0')[:u(b,24)]]
def getgu():
 out={}
 for name in ['loc/arc/resident.arc','eng/arc/resident_eng.arc','arc/facility/blacksmith.arc']:
  for n,t,b in arc(gu(name)):
   if '/table/' in n or 'table/' in n:out[n.split('/')[-1]]=b
 return out
def recs(d,name):
 b=d[name];n=u(b,4)
 assert (len(b)-8)%n==0
 m=(len(b)-8)//n
 return [b[8+j*m:8+j*m+m] for j in range(n)]
