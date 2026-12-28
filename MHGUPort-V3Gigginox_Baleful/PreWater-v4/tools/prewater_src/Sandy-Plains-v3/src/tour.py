from fields import *
from runtime import Q
from port import arc
from gather import fixed
TITLE=['Sandy Plains','Plaines de sable','Sandebene','Piane sabbiose','Llanos arenosos','砂原','砂原']
DESCRIPTIONS=[
'Gather in the Sandy Plains.\r\nThe blue supply box has your\r\nPaw Pass Ticket from the start.\r\nDeliver it to the red box\r\nwhen you’re ready to leave.',
'Explorez les Plaines de sable.\r\nLe ticket est disponible dès\r\nle départ dans le coffre bleu.\r\nDéposez-le dans le coffre rouge\r\npour rentrer.',
'Erkunde die Sandebene.\r\nDas Ticket liegt von Anfang an\r\nin der blauen Box. Gib es zum\r\nAbschluss in der roten Box ab.',
'Esplora le Piane sabbiose.\r\nIl biglietto è già nella cassa\r\nblu. Mettilo in quella rossa\r\nper tornare al campo base.',
'Explora los Llanos arenosos.\r\nEl ticket está en el baúl azul\r\ndesde el principio. Entrégalo\r\nen el rojo para regresar.',
'快來探索砂原吧！\r\n開始時就能從藍色補給箱領取票券，\r\n繳到紅色箱子即可返程。',
'快来探索砂原吧！\r\n开始时就能从蓝色补给箱领取票券，\r\n交到红色箱子即可返程。']
def labels(raw):
    # Grow only the first message section. Preserve all v5 labels including
    # the monster, forge materials and armor in the later resident blocks.
    assert struct.unpack_from('<4sHH',raw)==(b'MH4P',2,3)
    chunks=[]
    for j in range(3):
        tag,o,size=struct.unpack_from('<4sII',raw,32+j*12)
        b=raw[o:o+size]
        if j==0:
            assert tag==b'TXTA' and struct.unpack_from('<III',b,8)==(129,2,36)
            m=bytearray(b)
            pos=len(m);m.extend(bytes(7*3*4))
            struct.pack_into('<II',m,12,3,pos)
            for i,title in enumerate(TITLE):
                struct.pack_into('<3I',m,pos+i*12,*struct.unpack_from('<II',b,36+i*8),len(m))
                m.extend(title.encode()+b'\0')
            m.extend(bytes(-len(m)%4));b=m
        chunks.append((tag,b))
    out=bytearray(raw[:68])
    for i,(tag,b) in enumerate(chunks):
        struct.pack_into('<4sII',out,32+12*i,tag,len(out),len(b))
        out.extend(b)
    return bytes(out)

# MH3U lists just two species in the quest description. The actual placements
# are in the separate BDTQ. Use the first of the two groups, before any
# changes to a game's population. Dictionary keys are Cafe enemy IDs.
SPECIES={10:(0x1022,'Jaggi'),11:(0x1023,'Jaggia'),22:(0x1031,'Delex'),
         27:(0x1001,'Aptonoth'),29:(0x1019,'Rhenoplos'),30:(0x1007,'Felyne'),
         31:(0x1008,'Melynx'),33:(0x101b,'Altaroth'),37:(0x101a,'Bnahabra')}
@lru_cache(None)
def wildlife():
    b=(CAFE/'quest/btl/q_11603.quest_btl').read_bytes()
    assert struct.unpack_from('>4sII',b)==(b'BDTQ',2,66) and len(b)==16+66*45
    names=next(d for n,t,d in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if n.endswith('/Monster_eng'))
    names=names[-struct.unpack_from('>I',names,32)[0]:].split(b'\0')
    groups={}
    for i in range(66):
        off=12+45*i
        em,num,link=struct.unpack_from('>IIB',b,off)
        a,mode,state=b[off+14:off+17]
        if i==33:
            assert a==1 and prev==11
            break
        prev=a
        if em==80: # Two rock props from the sand-collapse event.
            assert names[em]==b'Rock' and a==8
            continue
        gu,name=SPECIES[em]
        assert names[em].decode()==name and link==255 and mode==1 and state in (0,2)
        x,y,z,rx,yaw,rz=struct.unpack_from('>6f',b,off+21)
        assert rx==rz==0 and 0<=yaw<=65535 and num in (1,2,3,4,255)
        h=floor(a,(x,y,z))
        # Snap grounded actors to the GU surface, especially on the solid
        # dunes. Flying insects retain their original altitude.
        if em!=37:y=h
        else:assert y>h+65
        groups.setdefault(a,[]).append((gu,99 if num==255 else num,link,mode,state,x,y,z,round(yaw)))
    assert sum(map(len,groups.values()))==31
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
    orig=(CAFE/'quest/us/q_11603.quest').read_bytes()
    titles=[];o=8
    for i in range(5):
        n=struct.unpack_from('<I',orig,o)[0];o+=4
        titles.append(orig[o:o+n].decode());o+=n
    assert struct.unpack_from('<H',orig,o)[0]==11603
    titles+=['採集之旅　砂原','采集之旅　砂原']
    for n,t,d in arc(read('loc/arc/quest/q0011198.arc')):
        n=n.replace('0011198',q).replace('z_m03d_11198','z_m05d_11199')
        b=bytearray(d.replace(b'0011198',q.encode()).replace(b'z_m03d_11198',b'z_m05d_11199'))
        if n.endswith('z_m05d_11199'):b=small()
        elif 'questLink/' in n:files[NX+n+'.qdl']=bytes(b)
        elif 'loc/quest/questData/' in n:
            assert b[18:21]==bytes([11,5,3])
            b[20]=5
            struct.pack_into('<I',b,12,Q)
            files[NX+n+'.ext']=bytes(b)
        elif '/questData/' in n:
            i=LANGS.index(n.split('/')[0])
            text=[v.decode() for v in d.split(b'\0')[-8:-1]]
            text[0]=titles[i];text[2]=DESCRIPTIONS[i].replace('’',"'")
            text[3]=['Jaggi, Altaroth','Jaggi, Altaroth','Jaggi, Altaroth','Jaggi, Altaroth','Jaggi, Altaroth','狗龍、甲蟲','狗龙、甲虫'][i]
            body=b''.join(v.encode()+b'\0' for v in text)
            b=b[:40]+('questData_'+q).encode()+b'\0'+body
            struct.pack_into('<I',b,32,len(body))
            files[NX+n+'.gmd']=bytes(b)
        elif '/supp/' in n:
            assert struct.unpack_from('<8H',b,24)==(1734,1)*4
            # Four cool drinks after the start-of-quest maps and tickets.
            from catalogue import itemnames
            drink=itemnames().index('Cool Drink')
            struct.pack_into('<8H',b,40,*([drink,2]*4))
        rows.append((n,t,b))
    files[NX+'loc/arc/quest/q'+q+'.arc']=pack(rows)
    print(port.quest(files.__getitem__,Q))
    return files
