from fields import *
Q=11197
from port import arc
from gather import fixed
TITLE=['Coastal Volcano','Volcan côtier','Küstenvulkan','Vulcano costiero','Volcán costero','海岸火山','海岸火山']
DESCRIPTIONS=[
'Gather at the Coastal Volcano.\r\nThe blue supply box has your\r\nPaw Pass Ticket from the start.\r\nDeliver it to the red box\r\nwhen you’re ready to leave.',
'Explorez le Volcan côtier.\r\nLe ticket est disponible dès\r\nle départ dans le coffre bleu.\r\nDéposez-le dans le coffre rouge\r\npour rentrer.',
'Erkunde den Küstenvulkan.\r\nDas Ticket liegt von Anfang an\r\nin der blauen Box. Gib es zum\r\nAbschluss in der roten Box ab.',
'Esplora il Vulcano costiero.\r\nIl biglietto è già nella cassa\r\nblu. Mettilo in quella rossa\r\nper tornare al campo base.',
'Explora el Volcán costero.\r\nEl ticket está en el baúl azul\r\ndesde el principio. Entrégalo\r\nen el rojo para regresar.',
'快來探索海岸火山吧！\r\n開始時就能從藍色補給箱領取票券，\r\n繳到紅色箱子即可返程。',
'快来探索海岸火山吧！\r\n开始时就能从蓝色补给箱领取票券，\r\n交到红色箱子即可返程。']
def labels(raw):
    # Grow only the first message section. Preserve all v5 labels including
    # the monster, forge materials and armor in the later resident blocks.
    assert struct.unpack_from('<4sHH',raw)==(b'MH4P',2,3)
    chunks=[]
    for j in range(3):
        tag,o,size=struct.unpack_from('<4sII',raw,32+j*12)
        b=raw[o:o+size]
        if j==0:
            old=struct.unpack_from('<I',b,16)[0]
            assert tag==b'TXTA' and struct.unpack_from('<III',b,8)==(129,3,old)
            m=bytearray(b)
            pos=len(m);m.extend(bytes(7*4*4))
            struct.pack_into('<II',m,12,4,pos)
            for i,title in enumerate(TITLE):
                struct.pack_into('<4I',m,pos+i*16,*struct.unpack_from('<III',b,old+i*12),len(m))
                m.extend(title.encode()+b'\0')
            m.extend(bytes(-len(m)%4));b=m
        chunks.append((tag,b))
    out=bytearray(raw[:68])
    for i,(tag,b) in enumerate(chunks):
        struct.pack_into('<4sII',out,32+12*i,tag,len(out),len(b))
        out.extend(b)
    return bytes(out)

# Use the initial MH3U tour population. Wroggi maps to a native
# small poison raptor in the installed GU roster.
SPECIES={48:(0x100b,'Wroggi'),78:(0x1029,'Slagtoth'),39:(0x101a,'Bnahabra'),
         29:(0x1019,'Rhenoplos'),21:(0x1028,'Uroktor'),31:(0x1008,'Melynx')}
@lru_cache(None)
def wildlife():
    b=(CAFE/'quest/btl/q_11701.quest_btl').read_bytes()
    assert struct.unpack_from('>4sII',b)==(b'BDTQ',2,57) and len(b)==16+57*45
    names=next(d for n,t,d in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if n.endswith('/Monster_eng'))
    names=names[-struct.unpack_from('>I',names,32)[0]:].split(b'\0')
    groups={}
    for i in range(29):
        off=12+45*i
        em,num,link=struct.unpack_from('>IIB',b,off)
        a,mode,state=b[off+14:off+17]
        if em==83:
            assert names[em]==b'Rock'
            continue
        gu,name=SPECIES[em]
        assert names[em].decode()==name and link==255 and mode==1 and state in (0,1,2)
        x,y,z,rx,yaw,rz=struct.unpack_from('>6f',b,off+21)
        assert rx==rz==0 and 0<=yaw<=65535 and num in (1,2,3,4,255)
        h=floor(a,(x,y,z))
        # Snap grounded actors to the GU surface, to prevent floating. Flying insects retain their original altitude.
        if em!=39:y=h
        else:assert y>h+65
        groups.setdefault(a,[]).append((gu,99 if num==255 else num,link,mode,state,x,y,z,round(yaw)))
    assert sum(map(len,groups.values()))==21
    return groups

def small():
    out=bytearray(b'esl\0'+struct.pack('<I',2)+bytes(56))
    for a,records in sorted(wildlife().items()):
        struct.pack_into('<I',out,8+4*(a-1),len(out))
        out+=struct.pack('<4sIH',b'ESD\0',0x20151214,len(records))
        for gu,num,link,mode,state,x,y,z,yaw in records:
            out+=struct.pack('<H10B3fIHHI',gu,num,205,link,a,mode,state,0,0,205,205,x,y,z,0,yaw,0,0)
    return bytes(out)
def quest(read):
    files={};rows=[]
    q=f'{Q:07}'
    titles=[pre+name for pre,name in zip(['Harvest Tour: ','Visite : ','Erntetour: ','Tour: ','Tour: ','採集之旅　','采集之旅　'],TITLE)]
    for n,t,d in arc(read('loc/arc/quest/q0011199.arc')):
        n=n.replace('0011199',q).replace('z_m05d_11199','z_m05d_11197')
        b=bytearray(d.replace(b'0011199',q.encode()).replace(b'z_m05d_11199',b'z_m05d_11197'))
        if n.endswith('z_m05d_11197'):b=small()
        elif 'questLink/' in n:files[NX+n+'.qdl']=bytes(b)
        elif 'loc/quest/questData/' in n:
            assert b[18:21]==bytes([11,5,5])
            b[20]=5
            struct.pack_into('<I',b,12,Q)
            files[NX+n+'.ext']=bytes(b)
        elif '/questData/' in n:
            i=LANGS.index(n.split('/')[0])
            text=[v.decode() for v in d.split(b'\0')[-8:-1]]
            text[0]=titles[i];text[2]=DESCRIPTIONS[i].replace('’',"'")
            text[3]=['Ioprey, Slagtoth','Ioprey, Slagtoth','Ioprey, Slagtoth','Ioprey, Slagtoth','Ioprey, Slagtoth','紅速龍、垂皮龍','红速龙、垂皮龙'][i]
            body=b''.join(v.encode()+b'\0' for v in text)
            b=b[:40]+('questData_'+q).encode()+b'\0'+body
            struct.pack_into('<I',b,32,len(body))
            files[NX+n+'.gmd']=bytes(b)
        elif '/supp/' in n:
            assert struct.unpack_from('<8H',b,24)==(1734,1)*4
            # Four pairs of Cool Drinks after the start-of-quest maps and tickets.
            from catalogue import itemnames
            drink=itemnames().index('Cool Drink')
            struct.pack_into('<8H',b,40,*([drink,2]*4))
        rows.append((n,t,b))
    files[NX+'loc/arc/quest/q'+q+'.arc']=pack(rows)
    print(port.quest(files.__getitem__,Q))
    return files
