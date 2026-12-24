"""Three regular Pub hunts. Single-target stats, no guests and no random rotation."""
from fields import *
from port import arc
import huntroutes as hr,tour,catalogue
from runtime import HUNTS

# Wii U ID, template, species ID, spawn actor, star, fee, payout, HR points
from roster import SPEC,TITLE
import extras
NATIVE={11204,11231,11403,11405}
def reference(read,q):
    if q in NATIVE:return list(arc(Path(f'scratch/sp5/gu/nativeNX/loc/arc/quest/q{q:07}.arc').read_bytes()))
    return list(arc(read(f'loc/arc/quest/q{q:07}.arc')))
def first_reward(rows,q):
    key={11204:'rem_131440',11231:'rem_130560',11403:'rem_130770',11405:'rem_130320',11493:'rem_921821'}.get(q)
    return next(r for r in rows if r[0].endswith('/'+key)) if key else next(r for r in rows if '/rem/rem_m' in r[0] and r[0].endswith('a'))
def report(m,i,a,d):
    name,title,flavor=TITLE[m];fail=d.split(b'\0')[-3].decode()
    prefix=['Hunt a ','Chasser ','Erjage ','Caccia ','Caza ','狩獵','狩猎'][i]
    if m==64 and i==0:prefix='Hunt an '
    sub=['Caravan Scout','Éclaireur','Karawanenspäher','Esploratore','Explorador','商隊斥候','商队斥候'][i]
    where=['Last seen in Area','Dernière observation en zone','Zuletzt gesichtet in Gebiet','Ultimo avvistamento in zona','Avistamiento en la zona','發現地點　區域','发现地点　区域'][i]+f' {a}'
    message=flavor+'\r\n'+where+'.' if i==0 else where
    return b''.join(x.encode()+b'\0' for x in [title,sub,message,'Jaggi\r\nRhenoplos',prefix+name,fail,''])
NAMES=[
 ('Rathian','Diablos','Black Diablos'),
 ('Rathian','Diablos','Diablos noire'),
 ('Rathian','Diablos','Schwarze Diablos'),
 ('Rathian','Diablos','Diablos nera'),
 ('Rathian','Diablos','Diablos Negra'),
 ('雌火龍','角龍','黑角龍'),('雌火龙','角龙','黑角龙')]
EN=[('Queen of the Grasslands','An Aptonoth herd scattered\r\nacross Area 3 this morning.\r\nThen we found the scorch marks.\r\nPlease clear the way before\r\nour caravan sets out.'),
    ('Horns Under the Sand','We saw twin tracks in Area 8.\r\nThen the sand rose up and took\r\na wheel clean off our wagon!\r\nBring Cool Drinks and keep\r\nan eye on the ground.'),
    ('Black Sand Rising','A black fin broke the surface\r\nin Area 10. I had just enough\r\ntime to dive out of the way.\r\nPlease hunt the Black Diablos\r\nbefore someone gets hurt.')]
def text_for(i,j,a,d):
    fields=[s.decode() for s in d.split(b'\0')[-8:-1]]
    name=NAMES[i][j]
    fields[0]=name+' · '+tour.TITLE[i]
    fields[1]=['Caravan Scout','Éclaireur','Karawanenspäher','Esploratore','Explorador','商隊斥候','商队斥候'][i]
    fields[2]=['','Dernière observation en zone','Zuletzt gesichtet in Gebiet','Ultimo avvistamento in zona','Avistamiento en la zona','發現地點　區域','发现地点　区域'][i]+f' {a}'
    if i==0:fields[0],fields[2]=EN[j]
    fields[3]=('Jaggi\r\nRhenoplos' if i<5 else ['狗龍、草食龍','狗龙、草食龙'][i-5])
    fields[4]=[['Hunt a ','Hunt a ','Hunt a '],['Chasser une ','Chasser un ','Chasser une '],
               ['Erjage eine ','Erjage einen ','Erjage eine '],['Caccia una ','Caccia un ','Caccia una '],
               ['Caza una ','Caza un ','Caza una '],['狩獵1頭']*3,['狩猎1头']*3][i][j]+name
    if not j:fields[6]=''
    return b''.join(s.encode()+b'\0' for s in fields)
def build(read,q):
    m,donor,target,actor,star,fee,money,hrp=SPEC[q]
    j=list(SPEC).index(q);src=f'{donor:07}';key=f'{q:07}'
    def templates(qid):return list(arc(read(f'loc/arc/quest/q{qid:07}.arc')))
    original=reference(read,donor)
    extra=m in TITLE
    tpl=templates(11256) if extra else original
    if extra:src='0011256'
    rows=[];files={}
    a,p=extras.spawn(m)
    boss=f'b_m05em{target&255:03}_{q%100:02}';zako=f'z_m05d_{q}'
    rows.append(('quest/boss/setEmMain/'+boss,0x2553701d,struct.pack('<fIIIf3f',1.,1,0,a,0.,*p)))
    rows.append(next(r for r in tpl if r[0].endswith('b_m00em000_00')))
    rows.append(('quest/zako/emSetList/'+zako,0x32ca92f8,tour.small()))
    rows.append(next(r for r in tpl if r[0].endswith('z_m00d_000')))
    rows.append(next(r for r in tpl if r[0].endswith('rem_000000')))
    reward=[]
    for mark,options in [('a',tpl),('b',templates(11255 if star<=12 else 11378))]:
        n,t,b=first_reward(original,donor) if mark=='a' else next(r for r in options if '/rem/rem_m' in r[0] and r[0].endswith(mark))
        assert sum(b[27:27+4*b[9]:4])==100
        reward.append(f'rem_sp{q}{mark}')
        rows.append(('quest/rem/'+reward[-1],t,b))
    n,t,d=next(r for r in templates(11379) if '/supp/' in r[0])
    supp=bytearray(d)
    assert struct.unpack_from('<8H',supp,24)==(catalogue.itemnames().index('Cool Drink'),2)*4
    if m not in (6,58):supp[136:]=bytes(32)
    rows.append(('quest/supp/supp_'+key,t,bytes(supp)))
    rows.append(next(r for r in tpl if '/plus/' in r[0]))
    refs=[boss]+['b_m00em000_00']*4+[zako]+['z_m00d_000']*2+reward+['rem_000000']*2+[reward[0] if m in (6,58) else 'rem_000000','supp_'+key,'0000']
    for n,t,d in tpl:
        if 'questLink/' in n:
            b=bytearray(d)
            for i,r in enumerate(refs):struct.pack_into('<16s',b,12+20*i,r.encode())
            suffix='.qdl'
        elif n.startswith('loc/quest/questData/'):
            b=bytearray(d.replace(src.encode(),key.encode()));suffix='.ext'
            if extra:
                ref=original[-1][2];assert len(ref)==369
                b[18]=star;b[214]=ref[214]
                struct.pack_into('<HH',b,32,target,1)
                b[100:113]=ref[100:113]
                if m==12:
                    b[105:109]=bytes([51,85,84,0]);b[112]=3
                if m==64:b[105:109]=bytes([81,97,87,2])
                if m==62:b[105]=67
                b[165:168]=bytes({11:[62,74,54],12:[64,78,55],13:[67,82,56],14:[72,85,57]}[star])
            assert len(b)==369 and b[18]==star and struct.unpack_from('<HH',b,32)==(target,1)
            assert struct.unpack_from('<H',b,100)[0]==actor
            struct.pack_into('<I',b,12,q);b[20:24]=bytes([5,0,50,3])
            b[29]=0;b[36:41]=bytes(5)
            for off,v in [(49,fee),(57,money),(65,round(money*.08)),(77,hrp)]:struct.pack_into('<I',b,off,v)
            if m not in (6,58):
                b[41:46]=bytes(5);b[94:100]=bytes(6)
                for off in (61,73,81):struct.pack_into('<I',b,off,0)
            else:assert struct.unpack_from('<BHH',b,41)==(8,target,1)
            b[85:88]=bytes(3)
            # Separate G-rank single hunts use DE's solo G2 and G4 health
            # rows. Retain the actor, variant, size and stamina of each target.
            if not extra:b[105]=67 if m==1 else 74
            b[113:165]=bytes(52);b[204:214]=bytes(10);b[215:223]=bytes(8)
            struct.pack_into('<H',b,367,0x380)
        elif '/questData/' in n:
            i=LANGS.index(n.split('/')[0]);suffix='.gmd'
            body=report(m,i,DISPLAY[a],d) if extra else text_for(i,j,DISPLAY[a],d)
            b=bytearray(d[:40]+('questData_'+key).encode()+b'\0'+body)
            struct.pack_into('<I',b,32,len(body))
        else:continue
        n=n.replace(src,key)
        files[NX+n+suffix]=bytes(b);rows.append((n,t,bytes(b)))
    assert len(files)==9 and 'questLink/' in rows[-9][0] and rows[-1][0].startswith('loc/quest/questData')
    files[NX+'loc/arc/quest/q'+key+'.arc']=pack(rows)
    print(port.quest(files.__getitem__,q),'starts in',DISPLAY[a])
    return files
def quests(read):
    assert list(SPEC)==list(HUNTS)
    return {name:d for q in SPEC for name,d in build(read,q).items()}
