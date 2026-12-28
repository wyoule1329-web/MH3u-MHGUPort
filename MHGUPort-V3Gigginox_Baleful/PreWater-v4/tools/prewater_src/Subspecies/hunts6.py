from runtime6 import *
from PIL import Image
import port,quests
POOLS6={
 STEEL:[[(SH,2,28),(CX,2,25),(JW,1,14),(SC,1,18),(1058,1,11),(1059,1,4)],
        [(CX,1,26),(SC,1,18),(SH,1,24),(JW,1,17),(328,2,12),(1059,1,3)]],
 GREEN:[[(GN,2,28),(DP,2,23),(RZ,1,18),(FN,2,17),(1134,1,10),(1135,1,4)],
        [(DP,1,23),(GN,1,21),(RZ,1,17),(FN,1,15),(1124,1,11),(1126,2,10),(1135,1,3)]]}
def hunt6(q):
 m,h,idx,cell=FAMILIES[q]
 steel=q==STEEL;key=f'{q:07}'
 rows=quest(11268)
 if steel:
  desc=['A Stench of Steel','Coastal Miner','We struck blue ore in Area 6.\r\nThen it rolled right over us!\r\nBring Deodorant. Even the\r\nrocks it scatters stink.', 'Ioprey\r\nUroktor','Hunt a Steel Uragaan']
  boss,small=rows[0][2],rows[2][2]
  data=rows[-1][2];area=5
  supp=bytearray(rows[7][2])
  assert not any(supp[120:136])
  struct.pack_into('<8H',supp,120,*[74,2]*4)
 else:
  desc=['A Shadow in the Leaves','Island Herbalist','I ducked the first tail slam\r\nand stood up just in time\r\nfor the second. That green\r\nblur is still out there!', 'Jaggia\r\nMoofah','Hunt a Green Nargacuga']
  boss=next(b for n,t,b in quest(11470) if n.endswith('/b_m06em037_00'))
  src=quest(11235);small=next(b for n,t,b in src if '/z_m06' in n)
  data=quest(11216)[-1][2];area=6
  supp=next(b for n,t,b in src if '/supp/'in n)
 bn=f'b_m{area:02}em{h:03}_{q%100}';sn=f'z_m{area:02}d_{q}';sup='supp_'+key
 names=[f'rem_s{q}a',f'rem_s{q}b']+['rem_000000']*3
 links=[bn]+['b_m00em000_00']*4+[sn]+['z_m00d_000']*2+names+[sup,'0000']
 out=[('quest/boss/setEmMain/'+bn,rows[0][1],boss),rows[1],('quest/zako/emSetList/'+sn,rows[2][1],small),rows[3],rows[4]]
 for i,pool in enumerate(POOLS6[q]):out.append(('quest/rem/'+names[i],rows[5][1],quests.reward(pool)))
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
   # G-rank native stat tiers and temperate G2 / G3 solo targets
   b[105:109]=bytes([82,97,90,2] if steel else [75,90,86,2])
   for off,money in zip((49,57,61,65,73,77,81),[1600,16200,0,1296,0,830,0]if steel else[1200,12600,0,1008,0,670,0]):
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
  path=NX+'mhgu_de/micon_'+size+'.tex';raw=live(path)
  sheet=np.array(tex.decode(raw));out=sheet.copy()
  for k,c in [(49,42),(54,43)]:
   x,y=k%9*112,k//9*112
   u,v=c%7*step,c//7*step
   assert not sheet[v:v+step,u:u+step,3].any()
   out[v:v+step,u:u+step]=np.asarray(Image.fromarray(source[y:y+112,x:x+112]).resize((step,step),Image.Resampling.LANCZOS))
  w,h,bpp,bh,off,length=tex.gu_layout(len(sheet),len(sheet),1,'bc3')[0]
  orig=tex.deswizzle(raw[24:],w,h,bpp,bh)
  new=tex.deswizzle(encode(raw,out)[24:],w,h,bpp,bh)
  for c in (42,43):
   x,y=c%7*step//4,c//7*step//4
   orig[y:y+step//4,x:x+step//4]=new[y:y+step//4,x:x+step//4]
  yield path,raw[:24]+tex.swizzle(orig,bpp,bh)
if __name__=='__main__':
 for q in FAMILIES:hunt6(q)
 for n,b in artwork():print(n,len(b))
