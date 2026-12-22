from armor9 import *
from look9 import hr
from PIL import Image
import port,quests
POOLS9={
 RUST:[[(RS,2,27),(RP,2,26),(RT,1,15),(1100,1,14),(1104,1,14),(1106,1,4)],
       [(RS,1,27),(RP,1,24),(RT,1,14),(1105,1,9),(1100,1,12),(1104,2,11),(1106,1,3)]],
 SAND:[[(BC,2,28),(BF,2,24),(BT,1,18),(BI,1,16),(BL,1,14)],
       [(BC,1,22),(BF,1,21),(BT,1,18),(BL,1,12),(BI,1,14),(1152,2,13)]]}
def hunt9(q):
 m,h,idx,cell=NEW[q]
 rust=q==RUST;key=f'{q:07}';rows=quest(11268);area=5
 if rust:
  desc=['A Hammer in the Sand','Caravan Blacksmith','I found tracks as wide as my\r\nforge. Then a tail smashed\r\nmy wagon flat! Get that\r\nbrute off the trade route.', 'Jaggi\r\nRhenoplos','Hunt a Rust Duramboros']
  spawn,point=8,5
 else:
  desc=['The Wind Has Fangs','Desert Scout','I saw a dust devil race up\r\nthe ridge. When it turned,\r\na pair of blue fangs came\r\nstraight for me!', 'Jaggi\r\nRhenoplos','Hunt a Sand Barioth']
  spawn,point=7,0
 boss=struct.pack('<fIIIf3f',1,1,0,spawn,0,*hr.points(m)[0][spawn][point])
 data=quest(11404 if rust else 11304)[-1][2]
 sp=gurows(11283);small=sp[2][2];supp=sp[7][2]
 bn=f'b_m{area:02}em{h:03}_{q%100}';sn=f'z_m{area:02}d_{q}';sup='supp_'+key
 names=[f'rem_s{q}a',f'rem_s{q}b']+['rem_000000']*3
 links=[bn]+['b_m00em000_00']*4+[sn]+['z_m00d_000']*2+names+[sup,'0000']
 out=[('quest/boss/setEmMain/'+bn,rows[0][1],boss),rows[1],('quest/zako/emSetList/'+sn,rows[2][1],small),rows[3],rows[4]]
 for i,pool in enumerate(POOLS9[q]):out.append(('quest/rem/'+names[i],rows[5][1],quests.reward(pool)))
 out+=[('quest/supp/'+sup,rows[7][1],bytes(supp)),rows[8]]
 files={}
 for n,t,d in rows[9:]:
  n=n.replace('0011268',key)
  if 'questLink/'in n:
   b=bytearray(d)
   for i,r in enumerate(links):struct.pack_into('<16s',b,12+20*i,r.encode())
   ext='.qdl'
  elif n.startswith('loc/quest/questData/'):
   b=bytearray(d.replace(b'0011268',key.encode()));ext='.ext'
   struct.pack_into('<I',b,12,q);b[18]=data[18];b[20]=area
   struct.pack_into('<HH',b,32,h,1)
   b[100:113]=data[100:113];b[165:168]=data[165:168]
   b[214]=200+cell
   # G-rank native stat tiers and temperate G3 / G4 solo targets
   b[105:109]=bytes([90,100,94,2] if rust else [82,97,90,2])
   for off,money in zip((49,57,61,65,73,77,81),[2000,20400,0,1632,0,1050,0]if rust else[1600,16200,0,1296,0,830,0]):
    struct.pack_into('<I',b,off,money)
  else:
   ext='.gmd';txt=desc+[d.split(b'\0')[-3].decode(),'']
   body=b''.join(t.encode()+b'\0'for t in txt)
   b=bytearray(d[:40]+('questData_'+key).encode()+b'\0'+body)
   struct.pack_into('<I',b,32,len(body))
  files[NX+n+ext]=bytes(b);out.append((n,t,bytes(b)))
 files[NX+'loc/arc/quest/q'+key+'.arc']=pack(out)
 print(port.quest(files.__getitem__,q))
 return files
def artwork():
 source=cafe_tex(next(b for n,t,b in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc')if 'td_icon_m'in n))
 for size,step in [('hd',144),('sd',72)]:
  path=NX+'mhgu_de/micon_'+size+'.tex';raw=base(path)
  sheet=np.array(tex.decode(raw));out=sheet.copy()
  for k,c in [(67,44),(47,45)]:
   x,y=k%9*112,k//9*112
   u,v=c%7*step,c//7*step
   assert not sheet[v:v+step,u:u+step,3].any()
   out[v:v+step,u:u+step]=np.asarray(Image.fromarray(source[y:y+112,x:x+112]).resize((step,step),Image.Resampling.LANCZOS))
  w,h,bpp,bh,off,length=tex.gu_layout(len(sheet),len(sheet),1,'bc3')[0]
  orig=tex.deswizzle(raw[24:],w,h,bpp,bh)
  new=tex.deswizzle(encode(raw,out)[24:],w,h,bpp,bh)
  for c in (44,45):
   x,y=c%7*step//4,c//7*step//4
   orig[y:y+step//4,x:x+step//4]=new[y:y+step//4,x:x+step//4]
  yield path,raw[:24]+tex.swizzle(orig,bpp,bh)
def purple():
 q=11277;rows=gurows(q)
 n,t,d=rows[-1];assert d[18]==12 and f.u(d,12)==q
 d=d[:18]+bytes([11])+d[19:];rows[-1]=n,t,d
 return {NX+n+'.ext':d,NX+f'loc/arc/quest/q{q:07}.arc':pack(rows)}
if __name__=='__main__':
 for q in NEW:
  print(q,list(hunt9(q))[:2])
 print(list(purple()))
 for n,b in artwork():print(n,len(b))
