from quills import *
def checkquest(out):
 q=out[DATA]
 assert port.quest(lambda k:out[k] if k in out else get(k),Q)[1]=='The Invisible Predator'
 assert q[26]==12 and q[18]==14 and q[:26]+q[27:]==get(DATA)[:26]+get(DATA)[27:]
 rows=list(arc(out[QUEST]))
 for k in (DATA,LINK):
  assert one(rows,Path(k).stem)==out[k]
 allowed=set(range(3258,3264))
 b=out[TUNDRA]
 assert b[944:]==tup(TUNDRA)[944:]
 assert b'Tower 3\0' in b and b'Tower (Night)' not in b
 txt=b[u(b,60):u(b,60)+u(b,64)]
 _,start,count,off=struct.unpack_from('<4I',txt,4)
 keys={(start+j)//2:txt[u(txt,off+j*4):].split(b'\0')[0].decode() for j in range(0,count,2)}
 assert keys.keys()==allowed
 print('G4 HR 13+ in both records, Tower 3, items:',', '.join(keys.values()))
 for j in [0,1,2,4]:
  name=out[LINK][172+j*20:188+j*20].split(b'\0')[0].decode()
  d=one(rows,'/'+name)
  lines=list(struct.iter_unpack('<HBB',d[24:24+4*d[9]]))
  assert len(lines)>0 and all(i in allowed and n>0 and p>0 for i,n,p in lines)and sum(x[2]for x in lines)==100
 record=out[CORE][0x179d00:0x179d00+468]
 assert h(record,4)==37 and list(record[6:10])==[10,20,30,40]
 p=42
 for length in record[24:28]:
  lines=list(struct.iter_unpack('<BBH',record[p:p+4*length]))
  assert all(i in allowed and n>0 and t>0 for t,n,i in lines) and sum(x[0] for x in lines)==100
  p+=4*length
  assert record[p:p+4]==b'\xff\0\0\0'
  p+=4
 print('All four quest pools and four result groups resolve only to Lucent IDs.')
def checkmon(out):
 seen=set();count=0;links=0;carves=0;types={b'rShellEffectParam':0x1eb12c38,b'rFreeUseParam':0x496f8f22,b'rProofEffectList':0x5a525c16,b'rFestaPelTiedSe':0x4541367c,b'rHitDataShell':0x4eb68cee,b'rHitSize':0x5653c1b0,b'rBodyData':0x1ac7b52d}
 rows=list(arc(out[MON]));d={(n,t):b for n,t,b in rows}
 for n,t,b in rows:
  if t==0x73850d05:assert set(struct.iter_unpack('<II',b[12:]))<=seen
  if t==DEF and '_02_shell'in n:
   num,defs,p=xfs.defs(b)
   assert len(defs)==3 and defs[0][0]==DEF
   a=p+37;qty=u(b,a-4)
   assert num==qty+2
   for j in range(qty):
    end=a+4+u(b,a+4);it=b[a:end];a=end
    assert h(it,0)==5 and h(it,2)==j+2 and len(it)==274
    assert b'\x02null'not in it
    count+=1
   assert a==p+24+u(b,p+24)
   for kind,path in re.findall(rb'\x02(?!null)(\w+)\0([\w\\]+)\0',b):
    path=path.decode().replace(chr(92),'/')
    assert (hashpath(path),types[kind])in seen,(kind,path)
    if path.startswith('shell/'):assert '_02_'in path
    links+=1
  if n.startswith('enemy/hagi/hagi_s'):
   assert b[:2]==b'\3\1'
   for start in (0,b[8],b[14]):
    p=26+4*start;total=0
    while b[p]!=255:
     assert 3258<=h(b,p+2)<=3263 and b[p+1]>0
     total+=b[p];p+=4
    assert total==100
    carves+=1
  seen.add((hashpath(n),t))
 assert carves==15 and count==26
 for n,t,b in stock():
  if n.startswith('shell/'):assert d[n,t]==b
 hds=d[family(0)+'_hitdata',0x4eb68cee]
 assert hds[32]==2 and hds[40]==35 and h(hds,20)==60
 a=one(rows,'em037_00_attackdata')
 assert u(a,8)==86 and len(a)==16+32*86
 for j in range(86):
  x=a[16+32*j:48+32*j]
  poisoned=(j==85 or 42<=j<84 and x[25] in (8,9,12,13))
  if j in [17,30,38,41,59,72,80,83,84,85]:
   assert x[25]==8 and h(x,2)==34 and h(x,0)==(88 if j<84 else 0)
  if poisoned:assert x[16]==2 and x[24]==35
  elif x[25] in (8,9,12,13):assert x[16]==0
 g=emc.parse(one(rows,'em037_00_cmdtbl'))[1]
 assert all(b'\x14\x6e'in g[0][j]for j in (25,26))
 assert any(b'\0\7\1' in r for r in g[1]) and g[1][110][:3]==b'\0\1\x23'
 print(carves,'carve and shiny lists,',count,'nonempty shell patterns,',links,'resolved references, spin and poison data OK.')
def checkmap(out):
 original=list(arc(get(MAP)));new=list(arc(out[MAP]));count=0
 assert len(new)==len(original)
 for (n,t,b),(n1,t1,old) in zip(new,original):
  assert (n,t)==(n1,t1)
  if b==old:continue
  assert 'm18a01d-a-' in n and n.endswith(('g00','w00','g00-shell','w00-shell'))
  x,y=sbc.parse(b),sbc.parse(old)
  for key in ['tris','groups']:assert x[key]==y[key]
  for i,r in enumerate(x['parts']):
   o,k=r['pairs'][-2:]
   V=lambda z:np.frombuffer(z['verts'],'<f4').reshape(-1,4)[o:o+k]
   if i==0:assert np.array_equal(V(x),V(y))
   else:
    assert V(x)[:,1].max()<-2000 and np.allclose(V(x)-V(y),[0,-3200,0,0])
  count+=1
 assert count==4
 print('Tower 3 has clear platform and wall volumes in four collision resources. Ground mesh, camp, map data and all other entries match the previous build.')
def check(out):
 checkquest(out);checkmon(out);checkmap(out)
 b=out[CORE]
 attacks_test(b);drops_test(b);quills(b)
if __name__=='__main__':check({CORE:plugin(),MON:monster(),MAP:mapfix(),TUNDRA:labels(tup(TUNDRA)),**makequest()})
