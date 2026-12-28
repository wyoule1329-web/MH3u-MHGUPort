from dragon import *
from actor import ROOT
from gearinfo import *
from loot import record
from catalog import tables
from hashlib import sha256
from poses import coords
def patch(k):return (ROOT/k).read_bytes()
def rows(k):return read(patch(k))[1]
q=rows(quest(11160));ref=arc(11150)
assert len(q)==len(ref)==18
assert all(q[i][2]==ref[i][2]for i in [0,1,2,3,4,7,8])
d=patch(ext(11160))
assert d==q[-1][2] and up('<I',d,12)[0]==11160 and d[18]==14 and d[20]==26 and d[22]==35 and d[214]==220
assert {i for i,(r,s)in enumerate(zip(d,ref[-1][2]))if r!=s}=={12,214,*range(232,353,20)}
for k,t,d in q[9:17]:
 assert d==patch(k.replace(chr(92),'/')+('.qdl'if d==q[9][2]else'.gmd'))
 assert b'11150' not in d and b'm60206'not in d
assert gmd(q[10][2])[0]=='Rumble in the Great Desert'
for r in [2,5,6,7]:
 assert q[r][0].split(chr(92))[-1].encode() in q[9][2]
assert b'1160' in q[9][2]
print('PASS quest 11160 with G4, Great Desert, 35 min, 7 language files, stand-in, unchanged siege parameters, supplies and original spawn.')
mon=rows(JARC)
assert [(k,t)for k,t,d in mon]==[(own(k) if i in (*range(15),26,33,40,214,215,*range(64,69)) else k,t)for i,(k,t,d)in enumerate(dah)]
assert [i for i in range(len(mon))if mon[i][2]!=dah[i][2]]==[0,1,2,3,7,8,9,10,11,13,14,26,33,65,66,68,214,215]
m=tm.parse(mon[33][2]);host=tm.parse(dah[33][2])
for key in ('bone_list','remap','invbind','local','material_names'):assert m[key]==host[key]
assert all(verts(m,v)[:,16:20].max()<42 for v in m['mesh_list'])
assert len(m['vb'])==m['vertices']*28
for z in m['mesh_list']:
 for tri in model.strip_triangles(m['ib'],z['indexStart'],z['numIndices']):
  assert min(tri)>=z['vertexStart'] and max(tri)<z['vertexStart']+z['numVertices']
import surface
t,sk=surface.triangles(m)
rocks=[z for z in m['mesh_list']if z['group'] in points]
assert sorted(z['group']for z in rocks)==sorted(points)
for z in rocks:
 p=surface.coords(m,z);xx,zz=points[z['group']]
 j,h,wt=surface.surface(t,xx,zz)
 assert abs(p[:,1].min()-h+55)<1 and p[:,1].max()>h+100
 assert np.max(abs((p.min(0)+p.max(0))[[0,2]]/2-[xx,zz]))<0.5
 vb=verts(m,z)
 assert all((vb[:,a:b]==vb[:1,a:b]).all() for a,b in ((6,8),(16,20),(24,28)))
sand,=[z for z in m['mesh_list'] if z['material']==5]
src=tm.parse(x);orig=src['mesh_list'][23]
assert np.allclose(surface.coords(m,sand),surface.coords(src,orig),atol=.3)
assert (verts(m,sand)[:,20:24]==verts(src,orig)[:,20:24]).all()
print('PASS all eight outcrops cross the back surface and have rigid weights. One MH3U sand mesh with original UVs and positions.')
count=0
for k,t,d in mon:
 if d[:4]!=b'LMT\0':continue
 for j in clips(d,'<'):
  if j in (0,0xffffffff):continue
  assert np.isfinite(coords(m,d,j,'<')).all()
  count+=1
print('PASS all',len(mon),'internal resources in original order, 42 host joints,',m['vertices'],'vertices with in-range influences and indices,',count,'motion start poses decoded. Siege logic, effects and animation banks retained.')
for typ,s in [('hd',144),('sd',72)]:
 k=f'mhgu_de/micon_{typ}.tex';before=tex.decode(v(k));after=tex.decode(patch(k));delta=(before!=after).any(2)
 assert delta.sum()>s*s*.08
 assert delta[:s,s:2*s].sum()>s*s*.08
 delta[:s,s:2*s]=False
 delta[s*2:s*3,s*6:s*7]=False
 assert not delta.any()
print('PASS HD and SD icons use a blank and a duplicate tile. Every pixel outside these tiles matches the supplied build.')
z=patch('mhgu_de/tundra.bin');old=v('mhgu_de/tundra.bin')
from lucent import adjust
modded=adjust(old)
assert sum(a!=b for a,b in zip(old,modded))==7
assert list(sections(z))[:-2]==list(sections(modded))
recs=list(tables(z))[len(list(tables(old))):];assert len(recs)==54
new={}
for key,i,n,r,d in recs:
 idx,num,*_=db[key][-1]
 assert idx+num==i and key not in new,(key,i)
 new[key]=(i,n,d)
def tb(k):return new['table'+chr(92)+k]
def itemset(d,o):return {up('<H',d,p)[0] for p in range(o,len(d)-1,4)}-{0}
carves=itemset(mon[68][2],28);questdrop=itemset(q[5][2],24)|itemset(q[6][2],24);breaks=itemset(record()[42:130],2)
found=carves|breaks|questdrop
assert not found.intersection(range(3173,3191))
assert set(range(3292,3299))<=found
assert tb('itemData')[:2]==(3292,12)
def checkrecipe(d,start):
 m=itemset(d[start:start+16],0)
 assert len(m)==4 and m<=found and d[start+3]==2 and up('<H',d,start)[0]in range(3292,3299)
 assert up('<H',d,start+20)[0]==3299
for j in range(5):
 d=tb(f'armorCreateA{j:02}')[2];assert up('<2H',d)==(1412,1413);checkrecipe(d,10)
assert tb('armorSeriesData')[:2]==(1412,4)
for i in (0,1):
 assert up('<H',tb('armorSeriesData')[2],127*i+11)[0]==559+i
for n,_,slot in spec:
 nn=f'{n:02}';pre='weapon'+nn
 i,ct,d=tb(pre+'BaseData');assert ct=={1:3,4:2}.get(n,1) and up('<IH',d)==(i,slot)
 assert all(up('<H',a,4)[0]!=slot for a in wtable(n,'Base'))
 for start,num,f,h,payload in db['table'+chr(92)+pre+'BaseData']:
  assert all(up('<H',payload,j*len(payload)//num+4)[0]!=slot for j in range(num))
 assert tb(pre+'LevelData')[2][4:6]==bytes((i,1))
 assert tb(pre+'MsgData')[0]==i and new['GMD/'+pre+'MsgData'][0]==i*6
 d=tb('weaponCreateW'+nn)[2]
 assert up('<H',d,2)[0]==i and up('<H',tb('weaponProcessW'+nn)[2])[0]==i
 checkrecipe(d,6)
for category,num in [('player',40),('weapon',9)]:
 ls=list((ROOT/'arc'/category).rglob('*.arc'));assert len(ls)==num
 for p in ls:
  k=p.relative_to(ROOT).as_posix();assert k not in vs and k not in gs
  assert any(t==M and tm.parse(d)['meshes'] for name,t,d in rows(k))
print('PASS 43 appended data tables and 11 text blocks. All 9 weapon models use free slots. 40 armor archives, 10 forge pairs.')
print('PASS forge materials available from quest, body, back or part rewards. No Dah’ren items in these tables. Previous data sections match apart from seven Lucent rarity bytes.')
