"""Build individual G-rank hunts from the installed quest resources."""
from volcanic import *
import tour,catalogue
GU=Path('scratch/sp5/gu/nativeNX/loc/arc/quest')
DE={11256,11260,11397,11427,11379}
NOTES={
 44:('The Rolling Furnace','A Volvidon rolled straight\r\nthrough our camp supplies.\r\nCatch it before it gets to\r\nthe next caravan.'),
 1:('Cinders on the Coast','The fishermen saw a Rathian\r\npass low over the cove.\r\nHelp us get our boats back\r\nto shore.'),
 62:('Rose Among the Rocks','We found pink scales by\r\nthe trail. Our ore carriers\r\nrefuse to go any farther.'),
 2:('Wings Above the Crater','The king of the skies has\r\nclaimed the upper slopes.\r\nBring Flash Bombs.'),
 64:('Azure in the Ash','Blue wings cut through the\r\nash cloud this morning.\r\nKeep an eye overhead.'),
 9:('The Moving Mountain','The rumbling in the mine\r\nstarted again. This time\r\nwe saw the chin.'),
 19:('Beneath the Lava','Those clicks underfoot mean\r\nan Agnaktor is closing in.\r\nWatch where it surfaces.'),
 74:('A Short Fuse','Green slime is all over\r\nthe ore carts. Find the\r\nBrachydios before our\r\nnext shipment explodes.'),
 72:('Lightning in the Caldera','Red lightning flickers\r\nthrough the smoke. Stay\r\nclear of the dragonbugs.'),
 7:('Ravenous on the Rim','Something has eaten every\r\nlast scrap of our bait.\r\nNow it wants the crew.'),
 71:('A Hunger That Burns','A Deviljho shrouded in\r\nred mist has cornered our\r\nscouts. Get them out.'),
 63:('Gold in the Ashes','The prospectors went after\r\na glint of gold. They came\r\nrunning back without a\r\nsingle pickaxe.'),
 65:('Silver Over the Shore','A silver shadow has cut off\r\nthe path to the coast.\r\nClear a way for the crew.')}
def reference(read,q):
    return list(arc(read(f'loc/arc/quest/q{q:07}.arc') if q in DE else (GU/f'q{q:07}.arc').read_bytes()))
def reward(r):
    result=[x for x in r if '/rem/' in x[0] and x[2][9]]
    assert len(result)>=2
    return result[:2]
def report(i,m,d,a):
    fail=d.split(b'\0')[-3].decode()
    name=H[m][1]
    title,body=NOTES[m]
    by=['Coastal Scout','Éclaireur','Späher','Esploratore','Explorador','海岸斥候','海岸斥候'][i]
    where=['Last seen in Area','Dernière observation en zone','Zuletzt gesichtet in Gebiet','Avvistamento in zona','Avistamiento en zona','發現地點　區域','发现地点　区域'][i]+f' {DISPLAY[a]}'
    text=(body+'\r\n' if i==0 else '')+where+'.'
    if i:title=name+' · '+tour.TITLE[i]
    if i==0:obj=('Hunt an ' if name[0] in 'AU' else 'Hunt a ')+name
    else:obj=['','Chasser 1 ','Erjage 1 ','Caccia 1 ','Caza 1 ','狩獵1頭','狩猎1头'][i]+name
    wildlife='Ioprey\r\nUroktor' if i<5 else ['紅速龍、熔岩獸','红速龙、熔岩兽'][i-5]
    return b''.join(s.encode()+b'\0' for s in (title,by,text,wildlife,obj,fail,''))
def build(read,q):
    m=QIDS[q]
    donor,name,start,meal,sleep,star=H[m]
    target,actor=IDENT[m]
    tpl=reference(read,11256);reference_rows=reference(read,donor)
    ref=next(b for n,t,b in reference_rows if n.startswith('loc/quest/questData/'))
    assert len(ref)==369 and struct.unpack_from('<H',ref,32)[0]==target
    assert struct.unpack_from('<H',ref,100)[0]==actor and ref[18]==star
    src='0011256';key=f'{q:07}'
    rows=[];files={}
    a,p=spawn(m)
    boss=f'b_m05em{target&255:03}_{q%100:02}';zako=f'z_m05d_{q}'
    rows.append(('quest/boss/setEmMain/'+boss,0x2553701d,struct.pack('<fIIIf3f',1.,1,0,a,0.,*p)))
    rows.append(next(r for r in tpl if r[0].endswith('b_m00em000_00')))
    rows.append(('quest/zako/emSetList/'+zako,0x32ca92f8,tour.small()))
    rows.append(next(r for r in tpl if r[0].endswith('z_m00d_000')))
    rows.append(next(r for r in tpl if r[0].endswith('rem_000000')))
    names=[]
    for mark,(n,t,b) in zip('ab',reward(reference_rows)):
        assert sum(b[27:27+4*b[9]:4])==100
        names.append(f'rem_cv{q}{mark}')
        rows.append(('quest/rem/'+names[-1],t,b))
    n,t,d=next(r for r in reference(read,11379) if '/supp/' in r[0])
    supp=bytearray(d)
    assert struct.unpack_from('<8H',supp,24)==(catalogue.itemnames().index('Cool Drink'),2)*4
    supp[136:]=bytes(32)
    rows.append(('quest/supp/supp_'+key,t,bytes(supp)))
    rows.append(next(r for r in tpl if '/plus/' in r[0]))
    refs=[boss]+['b_m00em000_00']*4+[zako]+['z_m00d_000']*2+names+['rem_000000']*3+['supp_'+key,'0000']
    for n,t,d in tpl:
        if 'questLink/' in n:
            b=bytearray(d)
            for i,r in enumerate(refs):struct.pack_into('<16s',b,12+20*i,r.encode())
            suffix='.qdl'
        elif n.startswith('loc/quest/questData/'):
            b=bytearray(d.replace(src.encode(),key.encode()));suffix='.ext'
            b[18]=star;b[214]=ref[214]
            struct.pack_into('<HH',b,32,target,1)
            b[100:113]=ref[100:113];b[165:168]=ref[165:168]
            if m in (1,62):b[105]=67
            struct.pack_into('<I',b,12,q);b[20:24]=bytes([5,0,50,3])
            b[29]=0;b[31]=1;b[36:46]=bytes(10)
            for off in (49,57,65,77):b[off:off+4]=ref[off:off+4]
            b[94:100]=bytes(6)
            for off in (61,73,81):struct.pack_into('<I',b,off,0)
            b[85:88]=bytes(3)
            b[113:165]=bytes(52);b[204:214]=bytes(10);b[215:223]=bytes(8)
            struct.pack_into('<H',b,367,0x380)
        elif '/questData/' in n:
            i=LANGS.index(n.split('/')[0]);suffix='.gmd'
            body=report(i,m,d,a)
            b=bytearray(d[:40]+('questData_'+key).encode()+b'\0'+body)
            struct.pack_into('<I',b,32,len(body))
        else:continue
        n=n.replace(src,key)
        files[NX+n+suffix]=bytes(b);rows.append((n,t,bytes(b)))
    assert len(files)==9 and 'questLink/' in rows[-9][0] and rows[-1][0].startswith('loc/quest/questData')
    files[NX+'loc/arc/quest/q'+key+'.arc']=pack(rows)
    print(port.quest(files.__getitem__,q),'starts in',DISPLAY[a])
    return files
