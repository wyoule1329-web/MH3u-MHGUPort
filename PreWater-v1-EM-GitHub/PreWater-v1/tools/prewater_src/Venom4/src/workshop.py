"""New forge rows after the existing Lucent and map text blocks."""
from refs import *
from catalogue import itemnames
from hashlib import sha256
ITEMS=[470,473,475,479,481,472,520,522,524,521,523,519]
S,F,H,B,K,D,P,R,T,Q,C,U=range(3264,3276)
HUNT=11276
PEAK=11277
SUITS=[
 [[(H,2),(K,1),(S,3),(453,1)],[(H,3),(B,2),(D,2),(331,2)],[(B,3),(F,3),(S,2),(453,1)],[(H,2),(B,2),(F,2),(331,2)],[(B,2),(H,2),(D,2),(S,3)]],
 [[(P,2),(T,1),(R,3),(453,2)],[(R,4),(P,2),(U,1),(471,3)],[(T,3),(Q,3),(R,2),(453,1)],[(P,2),(C,2),(R,3),(331,3)],[(R,3),(T,2),(U,2),(471,2)]]]
# Series, GU model and motion family, MH3U label bank, first index, poison.
LINES={7:[(0,32,'Lsword2',25,26),(1,49,'Lsword2',47,30)],
       10:[(0,17,'Bow',10,0),(1,36,'Bow',17,0)],
       1:[(1,39,'Sword',81,30)],2:[(1,42,'Hammer',86,36)]}
NAMES=['Great Wroggi','Wroggi','Purple Ludroth']
def recipe(key,rec,j):
    assert len(rec)==4
    return key+b''.join(struct.pack('<HBB',item,num,2 if i==0 else 0) for i,(item,num) in enumerate(rec))+bytes(4)+struct.pack('<HH',[2196,2268][j],2)+bytes(8)
def items(d):
    cf=ELF.read_bytes()
    a=d.existing('itemData')
    assert len(a)==S
    rows=[]
    for i,sid in enumerate([617,620,624,846,628,622,841,844,847,843,846,840]):
        b=bytearray(a[sid])
        struct.pack_into('<I',b,0,S+i)
        b[5]=[6,5,7,7,8,5,7,7,7,6,6,6][i]
        struct.pack_into('<H',b,7,S+i+1)
        # Cafe itemData is a 20-byte record. Shared icon types have
        # different IDs in GU but use the same palette for these items.
        off=0xeef4d8+20*ITEMS[i]
        shape,color=cf[off+4:off+6]
        assert color==(7 if i<6 else 5)
        b[16]={24:12,32:10,15:11,10:13,11:14}[shape]
        b[17]=color
        price=[680,320,1800,1520,3800,430,2450,1930,2160,820,1040,1300][i]
        struct.pack_into('<II',b,19,price,price*10)
        rows.append(b)
    d.add('itemData',rows)
    d.strings('itemData',2*S,[[a[k][i] for i in ITEMS for k in ('Item00','ItemDetail')] for a in d.text])
    from journal import EXTRA
    d.strings('monsterName',289,[[a['Monster'][i] for i in (45,48,56)]+[t for _,_,t in EXTRA] for a in d.text])
def armor(d):
    stock=d.existing('armorSeriesData')
    assert len(stock)==1400
    series=[];parts=[[]for _ in range(5)];steps=[]
    for j,src in enumerate([786,821]):
        ident=len(stock)+2*j
        head=struct.pack('<4H',ident,ident+1,0,0)
        for gun in (0,1):
            from equip import ARM
            b=bytearray(stock[src+gun])
            struct.pack_into("<H",b,11,ARM[2*j+gun])
            struct.pack_into('<IH',b,0,ident+gun,ident+gun)
            struct.pack_into('<I',b,17,[9600,12500][j])
            struct.pack_into('<5b',b,23,*[(2,-2,0,-3,1),(-3,3,-1,0,1)][j])
            b[28:103]=bytes(75)
            skills=([1,69 if gun else 36,122,18] if not j else [33,79,78,1])
            for p in range(5):
                for i,skill in enumerate(skills):struct.pack_into('<Hb',b,28+p*15+i*3,skill,2 if i<3 else 1)
            b[108:113]=bytes([1,1,2,1,1])
            if j:b[116]=b[119]=11
            series.append(b)
        for p,rec in enumerate(SUITS[j]):parts[p].append(recipe(head+bytes(2),rec,j))
        mats=[H,S,B,H,K,453] if j==0 else [R,Q,P,T,453,441]
        for b in d.existing('armorProcessA00'):
            if f.h(b)==src:
                steps.append(head+b[8:13]+struct.pack('<HB',mats[f.h(b,8)-2],1)+bytes(22))
    assert len(steps)==12
    d.add('armorSeriesData',series)
    ix=[219,223,216,220,222]
    d.strings('armorSeriesData',14000,[[a[name+suffix][ix[p]+j*14+g] for j in range(2) for g in range(2) for suffix in ('','_Exp') for p,(name,_)in enumerate(f.PARTS)] for a in d.text])
    for p,rows in enumerate(parts):d.add(f'armorCreateA{p:02}',rows)
    d.add('armorProcessA00',steps)
    print('Armor defense', [b[106]for b in series])
def weapons(d):
    for kind,recipes in LINES.items():
        k=f'weapon{kind:02}'
        base=d.existing(k+'BaseData');lv=d.existing(k+'LevelData')
        first=len(base);order=max(f.h(x,len(x)-14) for x in base)+1
        bases=[];levels=[];msg=[];process=[];create=[];text=[[]for _ in range(7)]
        for j,src,key,n,poison in recipes:
            rec=[(H,3),(B,3),(S,5),(F,3)] if not j else [(R,4),(P,3),(C,3),(Q,4)]
            up=[(K,1),(B,3),(453,2),(331,3)] if not j else [(T,3),(P,3),(453,3),(471,4)]
            create.append(recipe(struct.pack('<3H',1,first+len(bases),0),rec,j))
            for final in (0,1):
                idx=first+len(bases)
                assert idx<256
                from equip import MODEL
                b=bytearray(base[src])
                struct.pack_into("<H",b,4,MODEL[kind,j])
                struct.pack_into('<I',b,0,idx)
                struct.pack_into('<BBBIB',b,9,1,0,7+j,44000+12000*j+26000*final,0)
                b[-15:]=bytes(15)
                b[-15]=11 if j else 5
                struct.pack_into('<H',b,len(b)-14,order+len(bases))
                if not final:b[-10:-8]=bytes([1,idx+1])
                a=bytearray([r for r in lv if r[4]==src][-1])
                struct.pack_into('<IBB',a,0,len(lv)+len(levels),idx,1)
                raw=240+j*10+final*40
                if kind==10:
                    b[17]=0
                    struct.pack_into('<HBBB',a,6,raw,0,10,2)
                else:
                    b[17]=6
                    struct.pack_into('<HBBH',a,8,raw,0,10,poison-5+5*final)
                    a[-1]=2
                bases.append(b);levels.append(a);msg.append(struct.pack('<I',idx))
                process.append(struct.pack('<HH',idx,1)+(b''.join(struct.pack('<HB',*p)for p in up)+bytes(4)+struct.pack('<HH',[2196,2268][j],2)+bytes(8) if final else bytes(28)))
                for i,t in enumerate(d.text):
                    text[i]+=[t[key][n+final],t[key+'_Exp'][n+final]]*3
        d.add(k+'BaseData',bases);d.add(k+'LevelData',levels);d.add(k+'MsgData',msg)
        d.strings(k+'MsgData',first*6,text)
        d.add(f'weaponCreateW{kind:02}',create)
        d.add(f'weaponProcessW{kind:02}',process)
        print('Weapons',kind,first,text[0][::6])
def buildgear():
    d=gear()
    items(d);armor(d);weapons(d)
    d.strings('HN_MonsterListMsg',254,[[
        "A pack leader whose throat sac fills\r\nwith venom. Break the sac to limit\r\nits poison clouds.",
        "This Royal Ludroth subspecies stores\r\npoison in its mane. Watch for a volley\r\nof venom as it charges.",
        "Small bird wyverns that hunt in packs.\r\nKeep an eye on their venomous spit.",
        "A pale Nargacuga that stalks the Tower.\r\nIt slips from sight in the moonlight\r\nand scatters poisonous tail spikes.",
        "A G-rank Crimson Fatalis. Watch for\r\nmeteors as it rises onto its hind legs."
    ]]*7)
    old=get(f.TUNDRA)
    d.pool-=(len(old)+15)&~15
    out=d.finish(old)
    print('Tundra package',len(out),'bytes')
    return out
if __name__=='__main__':buildgear()
