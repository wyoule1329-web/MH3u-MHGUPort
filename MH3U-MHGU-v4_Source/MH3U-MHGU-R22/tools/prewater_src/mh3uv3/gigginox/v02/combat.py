"""Bridge the supplied big-endian Gigginox attack geometry to GU's event indices."""
from scan import up,pk,pe,ku
import re, csv
# destination HTS -> MH3U group, selected components. Each NX group has
# at most four components in stock. Keep that cap for the flying press.
shape_map={
 0:(0,[0]), 3:(4,[0,1,2,3]), 4:(15,[0,1,2]), 5:(4,[0,1,2,3]),
 14:(16,[0,1,2]), 15:(5,[0]), 16:(1,[1]), 17:(4,[0,1,2,3]),
 18:(0,[0,1]), 20:(2,[0]), 21:(8,[0,1,2,3]), 22:(4,[0,1,2,3]),
 23:(1,[0,1]), 24:(11,[0,1,2]), 25:(2,[0]), 26:(9,[0,1]),
 27:(10,[0,1]), 28:(4,[0,1,2,3]), 29:(11,[0,1,2]), 30:(1,[0,1])}
def volumes(mapped):
 src=pe[19][2];n=up('<I',mapped,8)[0]
 assert n==32 and up('>I',src,8)[0]==19
 out=bytearray(mapped[:16+n*8])
 for i in range(n):
  count,p=up('<II',mapped,16+8*i)
  data=mapped[p:p+count*48]
  if i in shape_map:
   j,take=shape_map[i]
   size,start=up('>II',src,16+8*j)
   assert up('>H',src,start+40*(size-1))[0]==65535
   parts=[]
   for z in take:
    assert z<size-1
    a=start+40*z;b,c,kind=up('>3H',src,a)
    assert kind<=2 and src[a+6:a+12]==bytes.fromhex('0000000035b0')
    parts.append(pk('<3H6x4f4x3f4x',b,c,kind,*up('>7f',src,a+12)))
   data=b''.join(parts)
  assert len(data)%48==0 and len(data)<=4*48
  out[16+i*8:24+i*8]=pk('<II',len(data)//48,len(out))
  out.extend(data)
 return bytes(out)

def script(d,e,index):
 tab=up(e+'I',d,20)[0];n,p=up(e+'II',d,tab+16*index)
 return p,d[p:p+n]

# Only complete weighted branches containing single calls or single actions.
# Nested decisions, movement gates, and transitions are left intact.
pattern=re.compile(rb'\x0b\x01([\x00-\x02])\x02\x00((?:\x02\x01.(?:\x14.|\x00..)){3,})\x02\xff',re.S)
def decisions(d,e,index):
 start,code=script(d,e,index)
 for m in pattern.finditer(code):
  row=[]
  for x in re.finditer(rb'\x02\x01(.)(\x14.|\x00..)',m[2],re.S):
   row.append((start+m.start(2)+x.start(1),x[1][0],x[2][1] if x[2][0]==20 else -1))
  yield m.start(2)-2,m[1][0],row
def allocate(row,total):
 den=sum(w for _,w,_ in row)
 vals=[w*total//den for _,w,_ in row]
 for i in sorted(range(len(row)),key=lambda i:-(row[i][1]*total%den))[:total-sum(vals)]:vals[i]+=1
 assert sum(vals)==total and min(vals)>0
 return [(r[0],v) for r,v in zip(row,vals)]
def behaviour(d):
 # Use the MH3U first ground set's share of offensive choices per range.
 # GU calls 14/40 can branch back to attacks, so these ratios apply to the
 # initial choice only. Preserve the GU relative odds inside each class.
 data=bytearray(d);source=pe[17][2];share={}
 for off,r,row in decisions(source,'>',4):
  if off not in (7,65,118):continue
  assert sum(w for _,w,_ in row)==100
  share[r]=sum(w for _,w,s in row if s in {0,1,2,21,22,23,24,46,47})
 assert share=={0:62,1:42,2:65},share
 report=[]
 for idx,offsets in [(3,(8,65,107,1067,1109)),(16,(8,65,107,1386,1428))]:
  for off,r,row in decisions(d,'<',idx):
   if off not in offsets:continue
   assert sum(w for _,w,_ in row)==100 and all(s>=0 for _,_,s in row)
   actions=[x for x in row if x[2] not in (14,40)]
   other=[x for x in row if x[2] in (14,40)]
   for p,w in allocate(actions,share[r])+allocate(other,100-share[r]):data[p]=w
   assert sum(data[p] for p,_,_ in row)==100
   for p,w,s in row:report.append((idx,off,r,s,w,data[p],p))
 assert len(set(x[:2] for x in report))==10
 with open('choices.csv','w',newline='')as f:
  wr=csv.writer(f);wr.writerow(['Script','Branch','Range','Call','Old %','New %','EMC byte']);wr.writerows(report)
 return bytes(data)
