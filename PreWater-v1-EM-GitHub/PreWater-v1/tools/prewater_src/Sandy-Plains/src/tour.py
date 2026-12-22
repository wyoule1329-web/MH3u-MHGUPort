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

# MH3U q11603 lists Jaggi and Altaroth. The positions here are fitted to
# the map's floor outside transition cylinders. Keys are HUD area numbers.
HERDS={1:(10,[(640,670),(870,1080),(-320,820)]),
       2:(33,[(-250,-50),(120,260),(415,685)]),
       3:(10,[(-560,460),(170,990),(550,350)]),
       4:(33,[(-930,110),(-460,-70),(-300,300)]),
       5:(10,[(-1140,-350),(-860,-690),(-1240,310)]),
       7:(33,[(710,120),(410,-140),(350,250)]),
       8:(33,[(320,310),(960,420)]),
       9:(10,[(650,-1000),(-620,-770),(510,280)]),
       10:(10,[(510,330),(-450,-250),(10,910)])}
def small():
    b=(CAFE/'quest/us/q_11603.quest').read_bytes()
    assert b[-442:-440]==bytes([10,33])
    names=next(d for n,t,d in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if n.endswith('/Monster_eng'))
    names=names[-struct.unpack_from('>I',names,32)[0]:].split(b'\0')
    assert [names[k] for k in b[-442:-440]]==[b'Jaggi',b'Altaroth']
    out=bytearray(b'esl\0'+struct.pack('<I',2)+bytes(56))
    for a,label in enumerate(DISPLAY):
        if label not in HERDS:continue
        em,coords=HERDS[label];gu={10:0x1022,33:0x101b}[em]
        struct.pack_into('<I',out,8+4*(a-1),len(out))
        out+=struct.pack('<4sIH',b'ESD\0',0x20151214,len(coords))
        for j,(x,z) in enumerate(coords):
            y=floor(a,(x,0,z))
            assert y>-500
            out+=struct.pack('<H10B3fIHHI',gu,a,205,a,a,1,j,0,0,205,205,x,y,z,0,(j*21000+3100*a)%65536,0,0)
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
