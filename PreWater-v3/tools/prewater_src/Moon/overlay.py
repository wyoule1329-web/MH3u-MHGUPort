from load import *
MAP=NX+'loc/arc/stage/map_com/m39.arc'
# These are the six IDs allocated to Lucent by the existing forge.
SH,DA,RA,FA,TS,MO=range(3258,3264)
MATERIALS=set(range(SH,MO+1))
HR13=12  # questMessage 48 + 12 = "HR 13 and up".
# The GU Link slots are A, B, C, D, subquest. A condition-1 table
# starts with a fixed item. Keep v4's active third row and empty fourth.
POOLS={
 'rem_ln369a':(1,[(SH,1,24),(DA,1,24),(FA,2,14),(RA,1,18),(TS,2,17),(MO,1,3)]),
 'rem_ln369b':(1,[(DA,1,22),(SH,1,28),(RA,1,17),(FA,1,16),(TS,1,15),(MO,1,2)]),
 'rem_ln369c':(3,[(SH,1,30),(DA,1,25),(TS,1,15),(FA,1,15),(RA,1,15)]),
 'rem_ln369s':(1,[(FA,1,38),(RA,1,25),(DA,1,17),(SH,1,8),(TS,1,8),(MO,1,4)])}
SLOTS=('rem_ln369a','rem_ln369b','rem_ln369c','rem_000000','rem_ln369s')
ORIG=('rem_130370','rem_230081','rem_530032','rem_000000','rem_130370')
def rem(record):
    cond,lines=record
    assert len(lines)<=39 and sum(p for k,n,p in lines)==100
    out=bytearray(184)
    struct.pack_into('<fIBB',out,0,1.,1,cond,len(lines))
    for j,(k,n,p) in enumerate(lines):
        assert k in MATERIALS and p and n
        struct.pack_into('<HBB',out,24+4*j,k,n,p)
    out[27+len(lines)*4]=255
    return bytes(out)
def quest(read):
    assert port.sha(read(QUEST))=='cd1917c03112da4b881947d73b06b878e4fb6a95d08a2caac15ebfce828c0d43'
    a=bytearray(read(DATA))
    assert len(a)==369 and struct.unpack_from('<I',a,12)[0]==Q and a[18]==14 and a[26]==8
    a[26]=HR13
    l=bytearray(read(LINK))
    assert len(l)==308
    for j,(old,new) in enumerate(zip(ORIG,SLOTS)):
        p=172+j*20
        assert l[p:p+16].split(b'\0')[0].decode()==old
        struct.pack_into('<16s',l,p,new.encode())
    tables={DATA:bytes(a),LINK:bytes(l)}
    entries=[]
    emitted=False
    for n,t,b in arc(read(QUEST)):
        if n.startswith('quest/rem/'):
            if n.endswith('rem_000000'):
                entries.append((n,t,b))
            elif not emitted:
                entries.extend(('quest/rem/'+k,t,rem(v)) for k,v in POOLS.items())
                emitted=True
            continue
        for path in tables:
            if n==path[len(NX):].rsplit('.',1)[0]:
                assert b==read(path)
                b=tables[path]
        entries.append((n,t,b))
    assert emitted
    tables[QUEST]=arcpack.build([(n.replace('/','\\'),t,b) for n,t,b in entries],6)
    return tables

def makequest():
 # Verified against the GU result archive and the project's Lucent-v5 mapper.
 assert port.sha(core[0x179d00:0x179d00+468])=='ae16ad2307fbf82b709c51222a93a19ad0b75c66b966ff8a335a77b8d07fac54'
 return quest(get)
def labels(v):
 b=bytearray(v)
 tag,o,size=struct.unpack_from('<4sII',b,32);assert tag==b'TXTA'
 k,n,a=struct.unpack_from('<3I',b,o+8)
 assert k==129 and n==4
 # Repointing the other display names would affect other maps. Shorten only this string.
 for i,label in enumerate(['Tower 3','Tour 3','Turm 3','Torre 3','Torre 3','塔 3','塔 3']):
  p=o+u(b,o+a+4*(4*i+1))
  end=b.index(0,p)
  assert len(label.encode())<=end-p and p<o+size
  b[p:end]=label.encode().ljust(end-p,b'\0')
 return bytes(b)
def unghost(b):
 s=sbc.parse(b)
 # Original donor tower has two non-rendered destructibles. Preserve numbered
 # parts and their switches, keeping every face below the playable stage.
 assert [p['id'] for p in s['parts']] in ([0,2,1,4,3],[0,4,2,1,3],[0,1,3])
 v=np.frombuffer(s['verts'],'<f4').copy().reshape(-1,4)
 for p in s['parts'][1:]:
  k,c=p['pairs'][-2:]
  pts=v[k:k+c]
  assert pts[:,1].min()>-1000 and pts[:,1].max()<1200
  pts[:,1]-=3200
  # Keep the exact horizontal extents and original grid.
  box=np.frombuffer(p['bbox'],'<f4').copy().reshape(2,4)
  box[:,1]-=3200
  p['bbox']=box.tobytes()
 s['verts']=v.tobytes()
 boxes=np.stack([np.frombuffer(p['bbox'],'<f4').reshape(2,4) for p in s['parts']])
 s['bbox']=np.stack((boxes[:,0].min(0),boxes[:,1].max(0))).astype('<f4').tobytes()
 tree=bytearray(s['bvh']['raw'])
 tree[16:48]=s['bbox']
 def refresh(i):
  off=64+i*112;mask=tree[off]
  ids=struct.unpack_from('<4H',tree,off+4);kids=[]
  for j,index in enumerate(ids):
   if mask&(16<<j):child=boxes[index,:,:3]
   elif mask&(1<<j):child=refresh(index)
   else:continue
   np.frombuffer(tree,'<f4',24,off+16).reshape(6,4)[:,j]=child.ravel()
   kids.append(child)
  return np.array([np.min([x[0]for x in kids],0),np.max([x[1]for x in kids],0)])
 assert np.allclose(refresh(0),np.frombuffer(s['bbox'],'<f4').reshape(2,4)[:,:3])
 s['bvh']['raw']=bytes(tree);s['aabb']=sbc.build_aabbs(s)
 s['grids']=[sbc.build_grid(s,i,g['nx'],g['nz']) for i,g in enumerate(s['grids'])]
 vout=sbc.write_gu(s);chk=sbc.parse(vout)
 assert sbc.write_gu(chk)==vout and sbc.grid_mem(chk)==chk['gridmem']
 for i,g in enumerate(chk['grids']):
  assert sbc.build_grid(chk,i,g['nx'],g['nz'])['raw']==g['raw']
 return vout
def mapfix():
 rows=[];count=0
 for n,t,b in arc(get(MAP)):
  if 'm18a01d-a-' in n and n.endswith(('g00','w00','g00-shell','w00-shell')):
   b=unghost(b);count+=1
  rows.append((n,t,b))
 assert count==4
 return pack(rows)
def carve(b):
 assert len(b)==346 and b[:4]==b'\x03\x01\x12\x14'
 # Three v1 lists in the same slots, retaining the original number of rolls.
 groups=[[(SH,41),(DA,28),(RA,11),(FA,14),(TS,4),(MO,2)],[(TS,80),(DA,10),(RA,10)],[(SH,59),(DA,40),(MO,1)]]
 out=bytearray(b[:26]);out[6:26]=b'\xff'*20
 for i,pool in enumerate(groups):
  if i:out[(8 if i==1 else 14)]=(len(out)-26)//4
  assert sum(p for _,p in pool)==100
  for item,chance in pool:out.extend(struct.pack('<BBH',chance,1,item))
  out.extend(b'\xff\xff\0\0')
 assert len(out)==86 and out[:26]==b[:26]
 return bytes(out)+b'\xff\xff\0\0'*65
if __name__=='__main__':
 print([(k,len(v))for k,v in makequest().items()]);print(len(labels(tup(TUNDRA))));print(len(mapfix()))
