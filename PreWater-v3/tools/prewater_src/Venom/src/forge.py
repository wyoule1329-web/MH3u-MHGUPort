"""Lucent forge and carves. Append tables in the final data package, leaving v2 IDs alone."""
import struct
from collections import defaultdict
from build import LANGS,cafe_arc,pack
from port import arc,ROOT,NX
from names import TUNDRA
from hashlib import sha256
import runtime

IPS='exefs/FB08F1D20FD1204FE7070672777F869B.ips'
SUB='exefs/subsdk1'
EM=NX+'arc/enemy/em037_02.arc'
QUEST=NX+'loc/arc/quest/q0011369.arc'
FIRST=3264
SH,DA,RA,FA,TS,MO=range(FIRST,FIRST+6)
SCRAP=2354
MANTLE,LASH=1135,1124
ITEM3=(934,935,936,937,1292,1520)
PARTS=[('Helm',313),('Body',317),('Arm',310),('Waist',314),('Leg',316)]
# The Wii U helm used Ghostly Quartz. Use Meldspar in GU.
SUITS=[
 [(FA,3),(DA,3),(MO,1),(331,2)],
 [(SH,4),(RA,4),(DA,3),(MANTLE,2)],
 [(DA,6),(TS,4),(RA,4),(333,4)],
 [(SH,3),(FA,3),(LASH,2),(1106,1)],
 [(SH,2),(TS,4),(MO,1),(402,5)]]
# Each entry gives 3U's name block, index, poison, forge and optional derivation.
# Promote upgrade-only recipes into the forge menu so no old tree needs edits.
LINES={
 0:('Lsword',19,30,[(RA,5),(FA,2),(1134,5),(TS,5)],[(MANTLE,1),(FA,5),(TS,3),(MO,1)]),
 1:('Sword',23,26,[(SH,4),(DA,4),(LASH,3),(TS,5)],[(FA,6),(RA,4),(MO,1),(MANTLE,1)]),
 3:('Lance',61,24,[(SH,5),(DA,8),(TS,4),(FA,5)],[(RA,5),(MANTLE,1),(MO,1),(LASH,5)]),
 4:('Hbg',45,0,[(SH,6),(RA,3),(DA,4),(MO,1)],[]),
 6:('Lbg',59,0,[(SH,4),(RA,6),(TS,2),(MO,1)],[]),
 7:('Lsword2',20,25,[(SH,5),(LASH,2),(TS,4),(RA,3)],[(RA,5),(DA,8),(MO,1),(MANTLE,1)]),
 8:('Axe',12,27,[(SH,6),(TS,4),(DA,4),(FA,3)],[(RA,6),(FA,5),(MANTLE,1),(MO,1)]),
 9:('Gunlance',13,23,[(SH,5),(LASH,3),(DA,4),(FA,3)],[(RA,6),(MANTLE,1),(FA,4),(MO,1)]),
 10:('Bow',76,0,[(TS,4),(RA,3),(DA,5),(MO,1)],[]),
 11:('WSword',62,16,[(RA,6),(DA,4),(FA,3),(TS,1)],[(RA,8),(MANTLE,1),(418,4),(MO,1)]),
 12:('Pipe',14,28,[(DA,6),(RA,4),(TS,4),(MO,1)],[])}
u=lambda d,o=0:struct.unpack_from('<I',d,o)[0]
h=lambda d,o=0:struct.unpack_from('<H',d,o)[0]
def cstr(b,o):return b[o:b.index(0,o)].decode()
def sections(raw):
    assert raw[:4]==b'MH4P' and h(raw,4)==2
    for i in range(h(raw,6)):
        tag,o,n=struct.unpack_from('<4sII',raw,32+12*i)
        assert o+n<=len(raw)
        yield tag,raw[o:o+n]
def rows(t):
    for j in range(u(t)):
        r=struct.unpack_from('<6I2H3I',t,4+40*j)
        name=cstr(t,r[0])
        yield name,r,[t[o:o+r[7]] for o in range(r[10],r[10]+r[7]*r[9],r[7])]
def labels(t):
    for j in range(u(t)):
        k,base,n,o=struct.unpack_from('<4I',t,4+16*j)
        yield cstr(t,k),base,[[cstr(t,u(t,o+4*(lang*n+i))) for i in range(n)] for lang in range(7)]
def cafe_text(cafe,lang):
    f={}
    for name,_,b in cafe_arc(cafe/f'arc/ID/ID_res_{lang}.arc'):
        if b[:4]!=b'\0DMG':continue
        n,_,size=struct.unpack_from('>3I',b,24)
        f[name.split('/')[-1].removesuffix('_'+lang)]=[s.decode() for s in b[-size:].split(b'\0')[:n]]
    return f

def archives(gu):
    d={}
    for p in ('loc/arc/resident.arc','eng/arc/resident_eng.arc','arc/facility/blacksmith.arc'):
        for n,t,b in arc((gu/p).read_bytes()):
            if 'table/' in n:d[n.split('/')[-1]]=b
    return d

class Data:
    def __init__(self,z,gu,cafe):
        self.stock=archives(gu)
        self.text=[cafe_text(cafe,lang) for lang in LANGS[:5]]
        self.text+=self.text[:1]*2
        self.blocks=defaultdict(list)
        self.limits={}
        self.tables={}
        self.msg={}
        self.pool=0
        for p in z.namelist():
            if not ('/mhgu_de/' in p and p.endswith('.bin')):continue
            raw=z.read(p)
            self.pool+=(len(raw)+15)&~15
            for tag,b in sections(raw):
                if tag==b'TBLA':
                    for path,r,records in rows(b):
                        self.blocks[path.split('\\')[-1]].append((r[8],r,records))
                elif tag==b'TXTA':
                    for j in range(u(b)):
                        k,start,n,_=struct.unpack_from('<4I',b,4+16*j)
                        name=cstr(b,k)
                        self.limits[name]=max(start+n,self.limits.get(name,0))
    def existing(self,name):
        b=self.stock[name]
        n=u(b,4)
        size=(len(b)-8)//n
        assert n*size==len(b)-8
        allrows=[b[8+i*size:8+(i+1)*size] for i in range(n)]
        for start,r,more in sorted(self.blocks[name]):
            assert r[7]==size and start==len(allrows),(name,start,len(allrows))
            allrows.extend(more)
        return allrows
    def add(self,name,records):
        before=self.existing(name)
        base,r,_=max(self.blocks[name])
        assert all(len(b)==r[7] for b in records) and 0<len(records)*r[7]<=4032
        assert name not in self.tables
        self.tables[name]=(r[2:8],len(before),records)
    def strings(self,name,base,values):
        assert self.limits[name]==base,(name,self.limits[name],base)
        assert len(values)==7 and len(set(map(len,values)))==1
        self.msg[name]=(base,values)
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
        assert self.pool+len(result)<1536*1024
        print('Mod data pool upper estimate',self.pool+len(result),'of',1536*1024)
        return bytes(result)

def items(d):
    a=d.existing('itemData')
    assert len(a)==FIRST
    new=[]
    for j,k in enumerate([1119,1122,1129,1132,1126,1135]):
        b=bytearray(a[k])
        struct.pack_into('<I',b,0,FIRST+j)
        b[5]=9 if j==5 else 8
        struct.pack_into('<H',b,7,FIRST+j+1)
        b[17]=0
        price=[5400,6000,7200,6850,5350,26000][j]
        struct.pack_into('<II',b,19,price,10*price)
        new.append(b)
    d.add('itemData',new)
    d.strings('itemData',2*FIRST,[[f[k][i] for i in ITEM3 for k in ('Item00','ItemDetail')] for f in d.text])

def create(head,recipe):
    assert len(recipe)==4 and SH<=recipe[0][0]<=MO
    return head+b''.join(struct.pack('<HBB',it,num,2 if k==0 else 0) for k,(it,num) in enumerate(recipe))+bytes(4)+struct.pack('<HH',SCRAP,2)+bytes(8)

def armors(d):
    a=d.existing('armorSeriesData')
    base=len(a)
    assert base==1398
    result=[]
    for g in range(2):
        b=bytearray(a[869+g])
        struct.pack_into('<IH',b,0,base+g,base+g)
        struct.pack_into('<I',b,17,21600)
        struct.pack_into('<5b',b,23,-2,2,-3,1,2)
        b[28:103]=bytes(75)
        for part,amounts in enumerate([(2,3,1,2),(3,1,2,2),(2,2,3,1),(1,2,2,3),(2,2,2,2)]):
            for j,(skill,pts) in enumerate(zip([70,82,83,73],amounts)):
                struct.pack_into('<Hb',b,28+15*part+3*j,skill,pts)
        b[103]=9
        b[106]=(112,67)[g]
        b[108:113]=bytes([2,1,2,1,2])
        b[116]=b[119]=11
        result.append(b)
    d.add('armorSeriesData',result)
    d.strings('armorSeriesData',base*10,[[f[k+suffix][idx+g] for g in range(2) for suffix in ('','_Exp') for k,idx in PARTS] for f in d.text])
    head=struct.pack('<4H',base,base+1,0,0)
    for part,rec in enumerate(SUITS):
        d.add(f'armorCreateA{part:02}',[create(head+bytes(2),rec)])
    mats=[(SH,1),(DA,1),(FA,1),(RA,1),(TS,2),(MANTLE,1)]
    process=[]
    for b in d.existing('armorProcessA00'):
        if h(b)!=869:continue
        lv=h(b,8)
        process.append(head+b[8:13]+struct.pack('<HB',*mats[lv-2])+bytes(22))
    assert len(process)==6
    d.add('armorProcessA00',process)

def weapons(d):
    for i,(key,num,poison,rec,up) in LINES.items():
        k=f'weapon{i:02}'
        base=d.existing(k+'BaseData')
        level=d.existing(k+'LevelData')
        first=len(base)
        gmd=d.stock[k+'MsgData_eng']
        names=gmd[-u(gmd,32):].split(b'\0')
        sid=next(j//6 for j,s in enumerate(names) if j%6==0 and s.startswith(b'Hidden '))
        tpl=[r for r in level if r[4]==sid][-1]
        assert first+bool(up)<256
        bases=[];levels=[];msg=[];proc=[]
        for j in range(1+bool(up)):
            ident=first+j
            final=j or not up
            b=bytearray(base[sid])
            struct.pack_into('<I',b,0,ident)
            struct.pack_into('<BBBIB',b,9,1,0,9 if final else 8,128000 if final else 82000,0)
            b[-15:]=bytes(15)
            b[-15]=11
            struct.pack_into('<H',b,len(b)-14,max(h(r,len(r)-14) for r in base)+1+j)
            if not final:b[-10:-8]=bytes([1,ident+1])
            a=bytearray(tpl)
            struct.pack_into('<IBB',a,0,len(level)+j,ident,1)
            raw=(315 if i==4 else 300) if final else 275
            if i in (4,6,10):
                struct.pack_into('<HBBB',a,6,raw,0,35,2)
            else:
                b[17]=6 # GU poison
                if i==8:
                    b[18]=0
                    struct.pack_into('<H',a,14,0)
                if i==11:
                    b[18]=0
                    struct.pack_into('<H',a,14,0)
                struct.pack_into('<HBBH',a,8,raw,0,30,poison if final else poison-5)
                a[-1]=2
            bases.append(b);levels.append(a);msg.append(struct.pack('<I',ident))
            step=struct.pack('<HH',ident,1)
            proc.append(step+(b''.join(struct.pack('<HB',*p) for p in up)+bytes(4)+struct.pack('<HH',SCRAP,2)+bytes(8) if j else bytes(28)))
        d.add(k+'BaseData',bases)
        d.add(k+'LevelData',levels)
        d.add(k+'MsgData',msg)
        d.strings(k+'MsgData',6*first,[[f[key+suffix][num+j] for j in range(len(msg)) for _ in range(3) for suffix in ('','_Exp')] for f in d.text])
        d.add(f'weaponCreateW{i:02}',[create(struct.pack('<3H',1,first,0),rec)])
        d.add(f'weaponProcessW{i:02}',proc)

def forge(z,gu,cafe):
    d=Data(z,gu,cafe)
    items(d)
    armors(d)
    weapons(d)
    return d.finish(z.read(ROOT+TUNDRA))

# All chances in GU's three carve lists, then the main and head-wound pools.
# The first two lists match the Wii U G body / tail data.
CARVES=(
 [(SH,1,41),(DA,1,28),(RA,1,11),(FA,1,14),(MANTLE,1,4),(MO,1,2)],
 [(LASH,1,80),(TS,1,10),(DA,1,10)],
 [(2129,1,75),(SH,1,24),(MO,1,1)])
REWARDS={
 'rem_130370':[(SH,1,16),(DA,1,19),(FA,2,12),(RA,1,15),(TS,2,14),(LASH,1,11),(1134,1,5),(MANTLE,1,5),(MO,1,3)],
 'rem_530032':[(FA,1,37),(RA,1,24),(DA,1,14),(TS,1,14),(MANTLE,1,7),(MO,1,4)]}
def loot(read):
    for path in (EM,QUEST):
        out=[]
        changes=0
        for n,t,b in arc(read(path)):
            key=n.split('/')[-1]
            if key=='hagi_s4_em037_00':
                assert len(b)==346 and h(b,4)==27
                c=bytearray(b[:26])
                for j,(pos,group) in enumerate(zip([None,8,14],CARVES)):
                    if pos is not None:c[pos]=(len(c)-26)//4
                    assert sum(p for _,_,p in group)==100
                    for item,count,chance in group:c.extend(struct.pack('<BBH',chance,count,item))
                    c.extend(b'\xff\xff\0\0')
                assert len(c)==86 and c[:26]==b[:26]  # preserve three list offsets and GU header
                b=c+b'\xff\xff\0\0'*((346-len(c))//4)
                changes+=1
            if key in REWARDS:
                group=REWARDS[key]
                assert len(b)==184 and sum(p for _,_,p in group)==100
                c=bytearray(b[:9])+bytearray(175)
                c[9]=len(group)
                for j,line in enumerate(group):struct.pack_into('<HBB',c,24+4*j,*line)
                c[27+4*len(group)]=255
                b=c
                changes+=1
            out.append((n,t,b))
        assert changes==(1 if path==EM else 2)
        yield path,pack(out)

# Main's allocation sizes and ID checks in the existing Definitive IPS32.
BOUNDS={0x6f3df8,0x6f90f4,0x6fa504,0x6fa7ec,0x6fba28,0x6fcebc,0x6fcf98,0x6fcfb0,0x6fd020,0x6fd0e0,0x6fd19c,
 0x7054e8,0x709438,0x7094ec,0x7094f4,0x72f2b0,0x72f890,0x72fa24,0x72fbf4,0x744394,0x78d9e4,
 0x383f14,0x383f38,0x383f78,0x383f88,0x383f9c,0x383fd8}
def increase(b,o):
    word=u(b,o)
    assert word&0xfff00000==0xe3000000 and FIRST-2<=word&4095<=FIRST,hex(word)
    struct.pack_into('<I',b,o,word+12)
def ips(raw):
    assert raw[:5]==b'IPS32' and raw[-4:]==b'EEOF'
    b=bytearray(raw)
    i=5
    todo=BOUNDS.copy()
    while i<len(b)-4:
        addr,n=struct.unpack_from('>IH',b,i)
        addr-=256
        assert n
        for a in sorted(todo):
            if addr<=a and a+4<=addr+n:
                increase(b,i+6+a-addr)
                todo.remove(a)
        i+=6+n
    assert not todo and i==len(b)-4,todo
    return bytes(b)
def module(raw):
    b=bytearray(raw)
    assert b[:4]==b'NSO0' and u(b,12)==0
    for address in (0x14448,0x144dc,0x14578):
        increase(b,256+address)
    # Use v2's centered arena HUD transform in both areas of this quest.
    o=256+0x179800+13*4
    assert b[o:o+4]==runtime.asm(0,'cmpeq r0,#1')
    b[o:o+4]=runtime.asm(0,'cmpeq r0,r0')
    for i in range(3):
        pos,_,size=struct.unpack_from('<III',b,16+i*16)
        if any(b[0xa0+i*32:0xc0+i*32]):
            b[0xa0+i*32:0xc0+i*32]=sha256(b[pos:pos+size]).digest()
    return bytes(b)
