from pathlib import Path
s=Path('Coastal-Volcano/src')
p=s/'land.py';x=p.read_text().replace("assert parts==1 and cafe[0xa4+28*na:0xa8+28*na]",'''head=0xa4+80*(parts-1)
    vo=np.zeros(nb,int);fo=np.zeros(na,int)
    for j in range(parts):
        start,length=struct.unpack_from('>IH',cafe,84+j*80+44)
        tri,ntri=struct.unpack_from('>IH',cafe,84+j*80+52)
        vertices,nvert=struct.unpack_from('>IH',cafe,84+j*80+60)
        vo[tri:tri+ntri]=vertices
        fo[start:start+length]=tri
    assert cafe[head+28*na:head+4+28*na]''').replace('o=0xa4+28*na','o=head+28*na').replace('na*7,0xa4','na*7,head').replace('assert max(i0','i0+=vo[i];i1+=vo[i];i2+=vo[i]\n        assert max(i0').replace("        polys+=","        t0+=fo[i]\n        if t1!=65535:t1+=fo[i]\n        polys+=")
x=x.replace("m002_000000","m005_000000").replace('0x9500','0x4b00').replace('if a==d:arr.append','if a==d and all(b[17]!=u for b in arr):arr.append')
x=x[:x.index('    result=[]')]+'''    result=[]
    for a in range(COUNT):
        addr,=struct.unpack_from('>I',elf,0xfb0650+4*a)
        row=addr-0x10000000+0xde4360
        result.append({0:0,1:1,3:2}[elf[row+52]])
    assert sorted(DISPLAY[a] for a,v in enumerate(result) if v)==[5,6,7,8,9,10]
    return result

'''+x[x.index('def common'):]
x=x.replace('        if t==sbc.T_SBC:',"""        if 'm05a11' in n:
            if t==0x65375d5:d=sis(11,(0,0,0),[])
        elif t==sbc.T_SBC:""").replace('*60/65','*60/50').replace('10000|','12000|')
x=x[:x.index('    import huntroutes')]+'    return pack(out)\n'
p.write_text(x)
p=s/'mapui.py';x=p.read_text()
x=x[:x.index('# Pixel')]+'''# Native silhouettes in stage order (including the base camp).
WINDOWS=[(258,426,288,464),(174,404,236,459),(288,366,374,468),(276,315,315,381),
         (321,135,440,255),(195,225,306,303),(147,318,192,372),(78,126,210,261),
         (201,50,344,166),(124,8,192,59),(102,30,176,84)]
'''+x[x.index('DIGITS'):];x=x.replace('map_06','map_11').replace('td_map_m02d','td_map_m05d').replace('/65000','/50000').replace('return zoom,result+[','return zoom+zoom[:1],result+result[:1]+[').replace("'m40'","'m42'").replace('camp drop','summit drop')
p.write_text(x)
p=s/'markers.py';x=p.read_text();x=x[:x.index('    cx,cy={')]+'''    cx,cy={1:(208,432),2:(334,420),3:(292,343),4:(396,199),5:(251,279),
           6:(172,350),7:(131,203),8:(273,109),9:(165,34),10:(131,68)}[a]
'''+x[x.index('    return ((cx'):];p.write_text(x.replace('range(1,12)','range(1,11)'))
p=s/'tour.py';x=p.read_text().replace('from runtime import Q','Q=11197')
for u,v in zip(['Sandy Plains','Plaines de sable','Sandebene','Piane sabbiose','Llanos arenosos','砂原'],['Coastal Volcano','Volcan côtier','Küstenvulkan','Vulcano costiero','Volcán costero','海岸火山']): x=x.replace(u,v)
x=x.replace('the Coastal','the Coastal').replace('Gather in the','Gather at the').replace('Explorez les','Explorez le').replace('die Küsten','den Küsten').replace('Esplora le','Esplora il').replace('Explora los','Explora el')
x=x.replace('assert tag==',"""old=struct.unpack_from('<I',b,16)[0]
            assert tag==""").replace('129,2,36','129,3,old').replace('7*3*4','7*4*4').replace('m,12,3,pos','m,12,4,pos').replace("'<3I',m,pos+i*12,*struct.unpack_from('<II',b,36+i*8)","'<4I',m,pos+i*16,*struct.unpack_from('<III',b,old+i*12)")
x=x[:x.index('# MH3U')]+'''# Use the initial MH3U tour population. Wroggi maps to a native
# small poison raptor in the installed GU roster.
SPECIES={48:(0x100b,'Wroggi'),78:(0x1029,'Slagtoth'),39:(0x101a,'Bnahabra'),
         29:(0x1019,'Rhenoplos'),21:(0x1028,'Uroktor'),31:(0x1008,'Melynx')}
'''+x[x.index('@lru_cache'):]
x=x.replace('11603','11701').replace('2,66','2,57').replace('16+66','16+57').replace('range(66)','range(29)')
x=x[:x.index('        if i==33')]+'''        if em==83:
            assert names[em]==b'Rock'
            continue
'''+x[x.index('        gu,name='):]
x=x.replace('state in (0,2)','state in (0,1,2)').replace('especially on the solid\n        # dunes.','to prevent floating.').replace('em!=37','em!=39').replace('==31','==21')
x=x[:x.index('    orig=')]+'''    titles=[pre+name for pre,name in zip(['Harvest Tour: ','Visite : ','Erntetour: ','Tour: ','Tour: ','採集之旅　','采集之旅　'],TITLE)]
    for n,t,d in arc(read('loc/arc/quest/q0011199.arc')):
        n=n.replace('0011199',q).replace('z_m05d_11199','z_m05d_11197')
        b=bytearray(d.replace(b'0011199',q.encode()).replace(b'z_m05d_11199',b'z_m05d_11197'))
        if n.endswith('z_m05d_11197'):b=small()
'''+x[x.index("        elif 'questLink/"):]
x=x.replace('[11,5,3]','[11,5,5]').replace('Jaggi, Altaroth','Ioprey, Slagtoth').replace('狗龍、甲蟲','紅速龍、垂皮龍').replace('狗龙、甲虫','红速龙、垂皮龙').replace('Four cool drinks','Four pairs of Cool Drinks')
p.write_text(x)
