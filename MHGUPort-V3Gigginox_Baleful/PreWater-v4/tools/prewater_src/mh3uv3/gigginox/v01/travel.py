from scan import *
import xf,copy
from struct import pack_into
# em004's stage 4 area list and patrol records, converted for the Tundra alias on stage 3.
def areas(d):
 assert up('>I',d,16)[0]==4
 count,pos=up('>II',d,20)
 return [up('>I',d,pos+16*j)[0]for j in range(count-1)]
zones=areas(pe[12][2]);assert zones==areas(pe[16][2])==[2,3,4,5,6]
# Alternate between feeding and cave areas. Stay within these five rooms even when tired.
# Read the real paired entrance and exit records in the supplied Tundra.
from routes import refs
def gates(a):
 d=refs()[f'stage/_point_pos/map03/m03a{a:02}']
 assert d[:4]==b'RPP\0' and len(d)==12+32*up('<I',d,8)[0]
 rows=list(it('<3fIHHfhBBI',d[12:]))
 return [b for b in zones if b!=a and {(r[3]&3,r[5]) for r in rows if r[8]==b and r[3]&3}=={(1,0),(1,2),(2,0),(2,2)}]
adj={a:gates(a)for a in zones}
assert adj=={2:[3,4,6],3:[2,5,6],4:[2,5],5:[3,4,6],6:[2,3,5]},adj
def sleep(a):
 if a not in adj:return {a:0}
 path=[a]
 while path[-1]!=5:
  path.append(min(adj[path[-1]],key=lambda z:distance(z,5)))
  assert len(path)<=5
 return {x:i for i,x in enumerate(path)}
def distance(x,y):
 if x==y:return 0
 if x not in adj or y not in adj:return 255
 if y in adj[x]:return 1
 if any(y in adj[a] for a in adj[x]):return 2
 return 3
def travel(i,d):
 if i==661:
  o=12+86*3;out=bytearray(d);out[o:o+86]=bytes(86)
  pack_into('<4H',out,o,sum(1<<a for a in zones),1<<3,1<<5,0)
  for a in zones:out[o+8+6*a:o+14+6*a]=d[o+8+6*(a if a in (3,6) else 1):o+14+6*(a if a in (3,6) else 1)]
  return bytes(out)
 root=xf.parse(d);assert xf.build(d,root)==d
 mine=[m for m in xf.walk(root) if m.get('mMapNo')==3]
 if i==659:
  for m in mine:
   for a,row in enumerate(m['mAreaSelDataArray']['mpArray']):
    for z in range(1,13):row[f'A{z:02}']=sleep(a).get(z,255) if m['mKind']==4 else distance(a,z)
 elif i==662:
  template=mine[0];sel=template['mAreaSelDataArray']['mpArray'][0];out=[]
  for a in zones:
   m=copy.deepcopy(template);m['mAreaNo']=a
   opts=[]
   for prev in adj[a]+[255]:
    t=sel.copy();t.update(Status=2 if prev!=255 else 0,BackArea=prev,Param=0,RouteNo=0)
    choices=[z for z in adj[a] if z!=prev]
    for j in range(4):
     t[f'Next{j+1}Area']=choices[j] if j<len(choices) else 255
     t[f'Next{j+1}Rand']=({1:[100],2:[50,50],3:[34,33,33]}[len(choices)][j] if j<len(choices) else 255)
    opts.append(t)
   m['mAreaSelDataArray']['mpArray']=opts;out.append(m)
  arr=root['RouteFindDataResource']['mpArray']
  root['RouteFindDataResource']['mpArray']=out+[x for x in arr if x.get('mMapNo')!=3]
 result=xf.build(d,root);assert xf.parse(result)==root
 return result
