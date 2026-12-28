from creatures import *
import tour,port
POOLS={
 HUNT:[[(H,1,27),(B,1,25),(F,2,15),(S,2,14),(D,1,10),(K,1,9)],
       [(B,1,21),(H,1,27),(K,1,12),(453,2,15),(S,2,15),(F,2,10)],
       [(S,2,40),(D,2,30),(F,2,30)]],
 PEAK:[[(R,2,30),(P,1,24),(T,1,16),(Q,2,10),(C,2,10),(U,1,10)],
       [(P,1,25),(R,1,15),(T,1,20),(471,2,15),(453,2,15),(C,2,10)]]}
def reward(pool):
    assert sum(p for _,_,p in pool)==100
    b=bytearray(184);struct.pack_into('<fIBB',b,0,1.,1,1,len(pool))
    for j,row in enumerate(pool):struct.pack_into('<HBB',b,24+4*j,*row)
    b[27+len(pool)*4]=255
    return bytes(b)
def wildlife():
    out=bytearray(tour.small());count=0
    for a in range(1,15):
        o=f.u(out,8+4*(a-1))
        if not o:continue
        for i in range(f.h(out,o+8)):
            pos=o+10+36*i
            if f.h(out,pos)==0x100b:
                struct.pack_into('<H',out,pos,0x1022)
                count+=out[pos+2]
    assert count==4,count
    return bytes(out)
def questfile(q):
    gw=q==HUNT
    tpl=quest(11263);key=f'{q:07}'
    ref=quest(11278 if gw else 11246)
    data=ref[-1][2]
    if gw:
        a,p=v.spawn(45)
        boss='b_m05em085_76';small='z_m05d_11276'
        bd=struct.pack('<fIIIf3f',1.,1,0,a,0.,*p);sd=wildlife()
        text=['Fangs in the Fumaroles','Coastal Scout','Our miners found a pack of\r\nWroggi in Area 2. Dodge the\r\npoison spit and help us\r\nclear a path to the mine.','Wroggi\r\nUroktor','Hunt a Great Wroggi','Slay 2 Wroggi']
    else:
        boss='b_m04em047_77';small='z_m04d_11277'
        bd=ref[0][2];sd=ref[2][2]
        assert f.u(bd,12)==7
        text=['Plum in the Mist','Yukumo Herbalist','A purple mane surfaced in\r\nArea 7. Then the fish began\r\nto float. Bring Antidotes\r\nand find the culprit.','Gargwa\r\nLudroth','Hunt a Purple Ludroth','']
    rows=[('quest/boss/setEmMain/'+boss,tpl[0][1],bd),tpl[1],('quest/zako/emSetList/'+small,tpl[2][1],sd),tpl[3],tpl[4]]
    names=['rem_000000']*5
    for j,pool in zip([0,1,4],POOLS[q]):
        names[j]='rem_v'+str(q)+'absrs'[j]
        rows.append(('quest/rem/'+names[j],tpl[5][1],reward(pool)))
    supp=bytearray(next(b for n,t,b in ref if '/supp/' in n))
    assert len(supp)==168
    supp[136:]=bytes(32)
    assert not any(supp[120:136])
    struct.pack_into('<8H',supp,120,*([13,2]*4))
    rows+=[('quest/supp/supp_'+key,tpl[7][1],bytes(supp)),tpl[8]]
    links=[boss]+['b_m00em000_00']*4+[small]+['z_m00d_000']*2+names+['supp_'+key,'0000']
    files={}
    for n,t,d in tpl[9:]:
        n=n.replace('0011263',key)
        if 'questLink/' in n:
            b=bytearray(d)
            for i,r in enumerate(links):struct.pack_into('<16s',b,12+20*i,r.encode())
            suffix='.qdl'
        elif n.startswith('loc/quest/questData/'):
            b=bytearray(d.replace(b'0011263',key.encode()));suffix='.ext'
            b[18:24]=data[18:24]
            b[100:113]=data[100:113];b[165:168]=data[165:168]
            b[214]=data[214] if gw else quest(11130)[-1][2][214]
            b[103]=0
            struct.pack_into('<I',b,12,q)
            struct.pack_into('<HH',b,32,0x255 if gw else 47,1)
            if gw:
                b[41:46]=struct.pack('<BHH',1,0x1022,2)
                b[94:96]=quest(11156)[-1][2][94:96]
            else:
                b[105:109]=bytes([76,92,88,2])
                b[165:168]=quest(11130)[-1][2][165:168]
            for off,money in zip((49,57,61,65,73,77,81),[600,6000,1200,480,120,340,40] if gw else [1100,10800,0,864,0,565,0]):
                struct.pack_into('<I',b,off,money)
        else:
            suffix='.gmd'
            parts=text[:-1]+[d.split(b'\0')[-3].decode(),text[-1]]
            body=b''.join(s.encode()+b'\0' for s in parts)
            b=bytearray(d[:40]+('questData_'+key).encode()+b'\0'+body)
            struct.pack_into('<I',b,32,len(body))
        files[NX+n+suffix]=bytes(b);rows.append((n,t,bytes(b)))
    files[NX+'loc/arc/quest/q'+key+'.arc']=pack(rows)
    print(port.quest(files.__getitem__,q))
    return files
if __name__=='__main__':
    for k in POOLS:questfile(k)
