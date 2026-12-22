from state import *
import armor
from itertools import groupby
from forge import sections,u
# The 64 KiB larger pool is allocated by the matching module.
def finish(self,old):
    n=len(self.tables)
    t=bytearray(4+40*n)
    struct.pack_into('<I',t,0,n)
    for j,(key,(meta,base,records)) in enumerate(self.tables.items()):
        o=len(t)
        t.extend(b''.join(records))
        t.extend(bytes(-len(t)%4))
        struct.pack_into('<6I2H3I',t,4+40*j,len(t),0,*meta,base,len(records),o)
        t.extend(('table\\'+key).encode()+b'\0')
        t.extend(bytes(-len(t)%4))
    n=len(self.msg)
    m=bytearray(4+16*n)
    struct.pack_into('<I',m,0,n)
    cache={}
    def put(s):
        assert s and '\0' not in s
        if s not in cache:
            cache[s]=len(m)
            m.extend(s.encode()+b'\0')
        return cache[s]
    for j,(key,(base,langs)) in enumerate(self.msg.items()):
        count=len(langs[0])
        o=len(m)
        m.extend(bytes(count*28))
        struct.pack_into('<4I',m,4+16*j,put(key),base,count,o)
        for i,lang in enumerate(langs):
            for k,s in enumerate(lang):struct.pack_into('<I',m,o+4*(count*i+k),put(s))
        m.extend(bytes(-len(m)%4))
    chunks=list(sections(old))+[(b'TBLA',t),(b'TXTA',m)]
    result=bytearray(old[:32])+bytearray(12*len(chunks))
    struct.pack_into('<H',result,6,len(chunks))
    for j,(tag,b) in enumerate(chunks):
        struct.pack_into('<4sII',result,32+12*j,tag,len(result),len(b))
        result.extend(b)
    assert self.pool+len(result)<POOL
    print('Mod data pool upper estimate',self.pool+len(result),'of',POOL)
    return bytes(result)
def recipe(key,rec,j):
 return key+b''.join(struct.pack('<HBB',k,n,2 if i==0 else 0)for i,(k,n) in enumerate(rec))+bytes(4)+struct.pack('<HH',[2331,2354][j],2)+bytes(8)
REC=[
[[(JW,1),(SH,3),(CX,2),(331,2)],[(CX,3),(SC,2),(SH,2),(1058,1)],[(SH,3),(JW,1),(SC,2),(328,3)],[(CX,3),(SC,2),(SH,3),(417,2)],[(SH,3),(CX,2),(JW,1),(330,4)]],
[[(FN,2),(GN,3),(DP,2),(402,2)],[(DP,3),(GN,3),(RZ,1),(1134,1)],[(RZ,2),(FN,1),(GN,3),(415,3)],[(DP,2),(GN,3),(1124,1),(401,3)],[(GN,3),(RZ,2),(DP,2),(1126,2)]]]
def drops(d,elf):
 a=d.existing('itemData');assert len(a)==SH
 out=[]
 for j,base in enumerate([1049,1052,1054,1056,1119,1122,1129,1132]):
  off=0xeef4d8+20*ID3[j];b=bytearray(a[base])
  struct.pack_into('<I',b,0,SH+j);struct.pack_into('<H',b,7,SH+j+1)
  b[5]=elf[off+1];b[17]=elf[off+5]
  buy,sell=struct.unpack_from('>II',elf,off+12)
  assert 0<sell<buy
  struct.pack_into('<II',b,19,sell,buy);out.append(b)
 d.add('itemData',out)
 d.strings('itemData',SH*2,[[a[key][i]for i in ID3 for key in ('Item00','ItemDetail')]for a in d.text])
 d.strings('monsterName',293,[[a['Monster'][m]for m in (55,60)]for a in d.text])
 d.strings('HN_MonsterListMsg',259,[['The gas and bursting rocks of this\r\nsteel-blue brute cause Stench. Pack\r\nDeodorant and break its chin.', 'Its green coat conceals it among\r\nthe leaves. Beware a second tail\r\nslam and stunning tail spikes.']]*7)
def armorrows(d,elf):
 stock=d.existing('armorSeriesData');assert len(stock)==1404
 parts=[[]for _ in range(5)];steps=[];rows=[]
 ids=[273,277,270,274,276]
 for j,src in enumerate((910,869)):
  ident=1404+2*j;head=struct.pack('<4H',ident,ident+1,0,0)
  for g in (0,1):
   b=bytearray(stock[src+g]);struct.pack_into('<IH',b,0,ident+g,ident+g)
   mesh,mdl=armor.sets[j*2+g];struct.pack_into('<H',b,11,mdl)
   struct.pack_into('<I',b,17,[15200,12500][j])
   b[28:103]=bytes(75)
   for p,kind in enumerate([4,0,1,2,3]):
    o=equip.ptable(elf,0xf05be8+4*kind)+24*(ids[p]+38*j+g)
    a=elf[o:o+24];assert a[2]==a[3]==mesh
    b[23:28]=a[8:13];b[108+p]=a[13]
    for h,(skill,n) in enumerate(struct.iter_unpack('>Bb',a[14:])):
     # Swimming has no GU equivalent.
     if skill in (107,0):continue
     s={35:85,59:46,10:16,79:90,52:37,21:87,17:77,30:80,31:82,23:79}[skill]
     struct.pack_into('<Hb',b,28+p*15+h*3,s,n)
   rows.append(b)
  for p,rec in enumerate(REC[j]):parts[p].append(recipe(head+bytes(2),rec,j))
  mats=[SH,CX,SC,JW,1058,1059] if not j else [GN,DP,FN,RZ,1134,1135]
  for b in d.existing('armorProcessA00'):
   if f.h(b)==src:steps.append(head+b[8:13]+struct.pack('<HB',mats[f.h(b,8)-2],1)+bytes(22))
 assert len(steps)==12
 d.add('armorSeriesData',rows)
 d.strings('armorSeriesData',14040,[[a[key+s][ids[p]+38*j+g]for j in (0,1)for g in (0,1)for s in ('','_Exp')for p,(key,_)in enumerate(f.PARTS)]for a in d.text])
 for p,records in enumerate(parts):d.add(f'armorCreateA{p:02}',records)
 d.add('armorProcessA00',steps)
def blades(d,elf):
 for k,ls in groupby(armor.LINES,lambda t:t[0]):
  key=f'weapon{k:02}';base=d.existing(key+'BaseData');lv=d.existing(key+'LevelData')
  first=len(base);order=max(f.h(x,len(x)-14) for x in base)+1
  bases=[];levels=[];msgs=[];proc=[];create=[];text=[[]for _ in range(7)]
  for _,j,src,bank,num,cid,model,_ in ls:
   rec,up=([[(CX,4),(SH,4),(JW,1),(328,3)],[(SC,3),(JW,2),(SH,3),(1059,1)]],
           [[(GN,4),(DP,3),(RZ,2),(FN,2)],[(RZ,3),(FN,3),(DP,3),(1135,1)]])[j]
   create.append(recipe(struct.pack('<3H',1,first+len(bases),0),rec,j))
   for last in (0,1):
    idx=first+len(bases);assert idx<256
    off=equip.ptable(elf,0xf02d5c+4*k)+(num+last)*(100 if k in (4,6,10) else 28)
    assert struct.unpack_from('>H',elf,off)[0]==cid
    b=bytearray(base[src]);struct.pack_into('<IH',b,0,idx,model)
    struct.pack_into('<BBBIB',b,9,1,0,8+last,55000+46000*last,0)
    b[-15:]=bytes(15);b[-15]=[3,2][j];struct.pack_into('<H',b,len(b)-14,order+len(bases))
    if not last:b[-10:-8]=bytes([1,idx+1])
    a=bytearray([r for r in lv if r[4]==src][-1]);struct.pack_into('<IBB',a,0,len(lv)+len(levels),idx,1)
    raw=[285,255][j]+last*40
    if k in (4,6):
     # Preserve GU's native ammunition, recoil and special shot records.
     defense=elf[off+20] if k==4 and not j else 0
     affinity=struct.unpack_from('>b',elf,off+18)[0]
     assert affinity==(30 if j else -10)
     struct.pack_into('<HBbB',a,6,raw+(15 if k==4 else 0),defense,affinity,1+j)
    elif k==10:
     struct.pack_into('<HBBH',a,6,raw,0,30*j,0 if j else (24 if last else 22));a[12]=1+j
     # GU bow projectile profiles stay native
    else:
     defense,aff,element,power=struct.unpack_from('>BbBB',elf,off+12)
     assert element==1-j
     b[17]=element
     struct.pack_into('<HBbH',a,8,raw,defense,aff,power)
     a[-1]=1+j
    bases.append(b);levels.append(a);msgs.append(struct.pack('<I',idx))
    proc.append(struct.pack('<HH',idx,1)+(b''.join(struct.pack('<HB',*p)for p in up)+bytes(4)+struct.pack('<HH',[2331,2354][j],2)+bytes(8) if last else bytes(28)))
    for i,t in enumerate(d.text):text[i]+=[t[bank][num+last],t[bank+'_Exp'][num+last]]*3
  print(k,text[0][::6])
  d.add(key+'BaseData',bases);d.add(key+'LevelData',levels);d.add(key+'MsgData',msgs)
  d.strings(key+'MsgData',first*6,text)
  d.add(f'weaponCreateW{k:02}',create);d.add(f'weaponProcessW{k:02}',proc)
def buildgear6():
 d=tables();elf=ELF.read_bytes()
 drops(d,elf);armorrows(d,elf);blades(d,elf)
 old=live(f.TUNDRA);d.pool-=(len(old)+15)&~15
 return finish(d,old)
if __name__=='__main__':buildgear6()
