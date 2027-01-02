"""Lucent Nargacuga and the night Tower for the verified MH3uPort snapshot."""
import argparse, hashlib, json, struct, zipfile, zlib
from pathlib import Path
import numpy as np
from PIL import Image
import texture2ddecoder
import tower,hunt, arcpack, tex, addrlib, port, runtime, names
from port import NX,ROOT
Q=f'{runtime.Q:07d}'
LANGS=['eng','fre','ger','ita','spa','chT','chS']

def cafe_arc(p):
    buf=p.read_bytes()
    assert buf[:4]==b'\0CRA' and struct.unpack_from('>H',buf,4)[0]==16
    for i in range(struct.unpack_from('>H',buf,6)[0]):
        name,kind,n,size,off=struct.unpack_from('>64sIIII',buf,12+80*i)
        data=buf[off:off+n]
        if n!=size>>3:
            data=zlib.decompress(data)
        assert len(data)==size>>3
        yield name.split(b'\0')[0].decode().replace('\\','/'),kind,data

def cafe_tex(p):
    assert p[:4]==b'\0XET' and p[13] in (11,12)
    hdr=int.from_bytes(p[8:12],'big')
    w,h=(hdr>>13)&8191,hdr&8191
    fmt=0x31 if p[13]==11 else 0x32
    s=addrlib.getSurfaceInfo(fmt,w,h,1,1,4,0,0)
    linear=addrlib.deswizzle(w,h,1,fmt,0,1,s.tileMode,0,s.pitch,s.bpp,0,0,p[16:])
    fn=texture2ddecoder.decode_bc1 if fmt==0x31 else texture2ddecoder.decode_bc3
    pixels=np.frombuffer(fn(linear,w,h),np.uint8).reshape(h,w,4)[:,:,[2,1,0,3]].copy()
    if fmt==0x32:  # GX2 BC2 has four explicit alpha bits per texel
        a=np.frombuffer(linear,np.uint8,count=w*h).reshape(-1,16)[:,:8]
        pixels[:,:,3]=(np.stack([a&15,a>>4],-1)*17).reshape(h//4,w//4,4,4).transpose(0,2,1,3).reshape(h,w)
    return pixels

def resize(arr,w,h):
    return np.array(Image.fromarray(arr).resize((w,h),Image.Resampling.LANCZOS))

def encode(data,arr):
    h=tex.parse(data)
    assert arr.shape==(h['height'],h['width'],4)
    rep=tex.encode_gu(arr,tex.FMT_GU[h['fmt']],h['mips'])
    assert len(rep)==len(data) and tex.parse(rep)['offsets']==h['offsets']
    return data[:20]+rep[20:]

def pack(rows):
    return arcpack.build([(n.replace('/','\\'),t,bytes(b)) for n,t,b in rows],6)

def lucent(gu,cafe):
    src=list(cafe_arc(cafe/'arc/enemy/em061.arc'))
    bm=cafe_tex(next(b for n,t,b in src if n.endswith('/mod/em061_BM')))
    htd=next(b for n,t,b in src if b[:4]==b'\0DTH')
    assert struct.unpack_from('>I',htd,8)[0]==42
    rows=[]
    native=(gu/'arc/enemy/em037_00.arc').read_bytes()
    assert port.sha(native)=='161840448de51992ea970a7b9f24631cb0b5178efac135f64228115ab66615d8'
    edits=[]
    for n,t,data in port.arc(native):
        b=bytearray(data)
        if n.endswith('/mod/em037_00_BM'):
            h=tex.parse(b)
            arr=resize(bm,h['width'],h['height'])
            # Keep the MHGU material mask. The two versions use different alpha encodings.
            arr[:,:,3]=tex.decode(data)[:,:,3]
            b=encode(data,arr)
        elif t==0x3aabba02:
            b=hunt.command(data,next(b for _,typ,b in src if typ==t))
        elif n.endswith('em037_00_attackdata'):
            assert b[:4]==b'HDE\0' and len(b)==16+32*32
            # Shared attack rows. Wii U HTD encodes power as a BE halfword.
            for k in [5,6,9,10,17,30]:
                off=16+32*k+4
                power=struct.unpack_from('>H',htd,off)[0]
                assert 35<=power<=70
                struct.pack_into('<H',b,off,power)
        elif n.endswith('em037_00_00_hitdata'):
            # Nargacuga's damaging shell. Keep its original volume and level.
            assert b[:4]==b'HDS\0' and len(b)==72 and b[16+4]==60 and b[16+16]==0
            b[16+16]=2
        if b!=data:edits.append(n)
        rows.append((n,t,b))
    assert len(edits)==4
    return pack(rows)

def night(cafe,read):
    src={n.split('-')[-1].split('_BM')[0]:cafe_tex(b)
         for n,t,b in cafe_arc(cafe/'arc/stage/m25/m25a01.arc')
         if n.endswith('_BM') and ('-yozora' in n or '-moon' in n or '-jimen' in n or '-kabe1' in n)}
    out={}
    for part in ('a00','m34d'):
        rows=[]
        for n,t,data in port.arc(read(NX+f'arc/stage/m34d/{part}.arc')):
            b=data
            if t==0x241f5deb and 'm07a' in n and n.endswith('_BM'):
                arr=tex.decode(data).copy()
                h,w=arr.shape[:2]
                # The Tower Summit mesh uses two sky panels and a cloud layer.
                if 'sora' in n:
                    sky=resize(src['yozora09' if 'sora02' in n else 'yozora01'],w,h)
                    if 'sora02' not in n:
                        size=min(w,h)//4
                        moon=resize(src['moon01'],size,size)
                        region=sky[h//3:h//3+size,w//2:w//2+size,:3]
                        alpha=moon[:,:,3:4]/255.0
                        region[:]=np.clip(region*(1-alpha)+moon[:,:,:3]*alpha,0,255)
                    arr[:,:,:3]=sky[:,:,:3]
                else:
                    # Preserve the UV layout of the camp, arena and breakable rocks.
                    rgb=arr[:,:,:3].astype(float)
                    rgb*=np.array([0.44,0.55,0.77])
                    if 'jimen' in n or 'kabe' in n:
                        stone=resize(src['jimen' if 'jimen' in n else 'kabe1'],w,h)
                        rgb=rgb*0.83+stone[:,:,:3]*[0.11,0.14,0.19]
                    arr[:,:,:3]=np.clip(rgb,0,255)
                b=encode(data,arr)
            rows.append((n,t,b))
        out[NX+'arc/stage/m39d/'+part.replace('34','39')+'.arc']=pack(rows)
    out[tower.STAGE+'a01.arc']=tower.scene(cafe,read(NX+'arc/stage/m34d/a01.arc'))
    out[tower.COMMON]=tower.common(cafe,read)
    out.update(tower.hud(cafe,read))
    return out

CELL=37
ATLASES={NX+'mhgu_de/micon_sd.tex':72,NX+'mhgu_de/micon_hd.tex':144}
CHANGED={'exefs/subsdk1',names.TUNDRA,*ATLASES}

def icons(read,cafe):
    # USA Wii U monster -> icon table, BE u16 at 0xeeea28 in the
    # rpx2elf image. em059 / em060 / em061 correspond to 53 / 54 / 55.
    p=next(b for n,t,b in cafe_arc(cafe/'arc/ID/ID_com_eng.arc') if n.endswith('/td_icon_m_ID_eng'))
    assert zlib.crc32(p)==0xec36bfd0
    a=cafe_tex(p)
    icon=a[672:784,112:224]
    result={}
    for name,cell in ATLASES.items():
        orig=read(name)
        info=tex.parse(orig)
        assert info['fmt']==23 and info['mips']==1
        w,h,bpp,bh,_,size=tex.gu_layout(info['width'],info['height'],1,'bc3')[0]
        arr=tex.deswizzle(info['data'],w,h,bpp,bh)
        assert tex.swizzle(arr,bpp,bh)==info['data']
        x,y=(CELL%7)*cell,(CELL//7)*cell
        before=tex.decode(orig)
        assert not before[y:y+cell,x:x+cell,3].any()
        arr[y//4:(y+cell)//4,x//4:(x+cell)//4]=tex.bc_encode(resize(icon,cell,cell),'bc3').reshape(cell//4,cell//4,16)
        result[name]=orig[:24]+tex.swizzle(arr,bpp,bh)
        after=tex.decode(result[name])
        assert after[y:y+cell,x:x+cell,3].max()==255
        after[y:y+cell,x:x+cell]=before[y:y+cell,x:x+cell]
        assert np.array_equal(after,before)
    return result

def quest_text(cafe):
    data=(cafe/'quest/us/q_11824.quest').read_bytes()
    assert port.sha(data)=='fc63715cbb57db0cc5fce3a2349121963ff41ba97ce81b8d0ee3bf3133224a15'
    def field(pos):
        vals=[]
        for _ in range(5):
            n=struct.unpack_from('<I',data,pos-4)[0]
            vals.append(data[pos:pos+n].decode('utf-8'))
            pos+=n+4
        return vals
    result=dict(zip(LANGS,zip(*(field(o) for o in (12,526,636,143,330)))))
    result['chT']=('月下的隱形獵手','受驚的獵人','月光下，牠的身影突然消失了！\r\n只有一雙眼睛還在盯著我。\r\n小心飛來的毒棘！','狩獵一頭月迅龍','報酬金歸零或時間結束')
    result['chS']=('月下的隐形猎手','受惊的猎人','月光下，它的身影突然消失了！\r\n只有一双眼睛还在盯着我。\r\n小心飞来的毒棘！','狩猎一头月迅龙','报酬金归零或时间结束')
    return result

def quest(gu,cafe,read):
    donor=list(port.arc((gu/'loc/arc/quest/q0011216.arc').read_bytes()))
    template=list(port.arc(read(NX+'loc/arc/quest/q0011153.arc')))
    text=quest_text(cafe)
    resources=[e for e in donor if e[0].startswith('quest/rem/')]
    link_gu=next(b for n,t,b in donor if '/questLink/' in n)
    ext_gu=next(b for n,t,b in donor if n.startswith('loc/quest/questData/'))
    rows=[]
    files={}
    for name,t,data in template:
        b=bytearray(data)
        n=name.replace('0011153',Q).replace('11153',Q[-5:]).replace('b_m18em032_60','b_m18em037_69')
        if n.startswith('quest/rem/'):
            if resources:
                rows.extend(resources)
                resources=[]
            continue
        if '/questLink/' in n:
            b=b.replace(b'0011153',Q.encode()).replace(b'11153',Q[-5:].encode()).replace(b'b_m18em032_60',b'b_m18em037_69')
            b[168:268]=link_gu[168:268]
            files[NX+n+'.qdl']=bytes(b)
        elif n.startswith('loc/quest/questData/'):
            assert b[18:21]==bytes([14,5,18]) and b[100]==32 and ext_gu[100]==37
            struct.pack_into('<I',b,12,int(Q))
            b[31:46]=ext_gu[31:46]  # hunt one, subquest wound head
            b[100:105]=ext_gu[100:105]
            b[109:113]=ext_gu[109:113]
            b[214]=200+CELL
            b=b.replace(b'0011153',Q.encode())
            files[NX+n+'.ext']=bytes(b)
        elif '/questData/' in n:
            lang=n.split('/')[0]
            title,client,desc,obj,fail=text[lang]
            other=data.split(b'\0')[-5].decode()
            sub={'eng':'Wound its head','fre':'Blesser sa tête','ger':'Verwunde den Kopf',
                 'ita':'Feriscigli la testa','spa':'Hiérele la cabeza','chS':'破坏头部','chT':'破壞頭部'}[lang]
            strings=[title,client,desc,other,obj,fail,sub]
            body=b''.join(s.encode()+b'\0' for s in strings)
            b=b[:40]+('questData_'+Q).encode()+b'\0'+body
            struct.pack_into('<I',b,32,len(body))
            files[NX+n+'.gmd']=bytes(b)
        rows.append((n,t,b))
    files[NX+'loc/arc/quest/q'+Q+'.arc']=pack(rows)
    port.quest(files.__getitem__,int(Q))
    return files

def main():
    parser=argparse.ArgumentParser()
    for k in ['base','gu','cafe','out']:
        parser.add_argument(k,type=Path)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(a.base) as z:
        def read(n):return z.read(ROOT+n)
        files=quest(a.gu,a.cafe,read)
        print('Quest ready',flush=True)
        files[NX+'arc/enemy/em037_02.arc']=lucent(a.gu,a.cafe)
        print('Enemy ready',flush=True)
        files.update(night(a.cafe,read))
        print('Tower ready',flush=True)
        files['exefs/subsdk1']=runtime.extend(read('exefs/subsdk1'))
        files[names.TUNDRA]=names.labels(read(names.TUNDRA))
        files.update(icons(read,a.cafe))
        assert all(ROOT+n not in z.namelist() for n in files if n not in CHANGED)
        with zipfile.ZipFile(a.out/'Lucent-overlay.zip','w') as out:
            for n,b in sorted(files.items()):port.write(out,n,b)
        with zipfile.ZipFile(a.out/'Restore-original-files.zip','w') as out:
            for n in sorted(CHANGED):port.write(out,n,read(n))
    (a.out/'lucent-files.json').write_text(json.dumps({n:port.sha(b) for n,b in files.items()},indent=2)+'\n')
    print(len(files),'files')
if __name__=='__main__':main()
