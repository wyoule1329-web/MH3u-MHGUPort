"""Build only the replacement Glacial dual blades and two Lucent armor families."""
from gear import *
import json
from zipfile import ZipInfo,ZIP_DEFLATED

def fix_pair(blob):
    # Only resource directory names change. All original zlib streams remain intact.
    out=bytearray(blob)
    found=set()
    for i,(name,t,d) in enumerate(read(blob)[1]):
        if t not in (M,L):continue
        assert name in (r'weapon\w11\sou032\sou_l013',r'weapon\w11\sou032\sou_r013')
        found.add((name,t))
        pos=12+80*i+len(name)-3
        assert blob[pos:pos+3]==b'013'
        out[pos:pos+3]=b'032'
    assert len(found)==4
    return bytes(out)

def redirect_armor(data):
    out=bytearray(data)
    seen=[]
    for j,(tag,d) in enumerate(sections(data)):
        if tag!='TBLA':continue
        off=u('<I',data,36+j*12)[0]
        assert data[off:off+len(d)]==d
        for i in range(u('<I',d)[0]):
            r=4+i*40
            k=u('<I',d,r)[0]
            if d[k:d.index(0,k)]!=b'table\\armorSeriesData':continue
            stride,base,count,pos=u('<HIII',d,r+26)
            for q in (0,1):
                num=1398+q
                if not base<=num<base+count:continue
                at=off+pos+(num-base)*stride
                assert stride==127 and u('<I',data,at)[0]==num
                assert u('<H',data,at+11)[0]==533+q
                put('<H',out,at+11,569+q)
                seen.append(num)
    assert sorted(seen)==[1398,1399]
    return bytes(out)

def material(name,source,env,main,sphere,spec):
    # Pick the GU effect program by function, then restore the per-surface
    # Cafe alpha-test and rasterization state. Never clip solid surfaces.
    cut=bool(source[7]&8)
    assert cut==name.startswith('XfBA')
    if '_skin_' in name: template=('m','body',3)
    elif env: template=('f','body',3) if cut else ('m','arm',1)
    elif '_sym' in name: template=('m','arm',2) if cut else ('m','body',0)
    else: template=('f','helm',1) if cut else ('m','body',1)
    g,p,i=template
    w,buf,z=list(pmrl(arc(armor(g,342,p))))[i]
    w,buf=list(w),bytearray(buf)
    assert w[5]==0x108cf1c2 and not w[12]
    assert w[7]>>20==(0x8d9 if cut else 0x8c8)
    w[1]=crc(name)
    w[7]=(w[7]&~0xff00)|(((source[7]>>16)&255)<<8 if cut else 0)
    if source[5]==0x5342a0e0:
        w[5]=0x5342a1ce
        w[7]|=12<<16
    else:assert source[5]==0x108cf0d4
    for j,(a,b,c) in enumerate(z):
        if a&15==3:
            val={0x371dcdc3:main,0x382dcdc3:sphere,0x385dcdc3:spec}[a]
            assert val
        elif j==8 and '_skin_' not in name:
            assert a==0x57ddcdc0
            val=0xa826a57e if cut else 0x9e8c857f
        elif j==13:
            assert a==0x572dcdc0
            val=0x8e54a573 if cut else 0x171dd572
        else:continue
        put('<I',buf,j*12+4,val)
    return w,bytes(buf)

def lucent(g,srcid,dst,p):
    srcrows=raw(g,srcid,p)
    template=arc(armor(g,342+srcid-143,p))
    converted=bytearray(regear.convert_player(one(srcrows,M),one(template,M)))
    m=tm.parse(converted)
    target=stem(g,dst,p)
    source=dict((k,d) for k,t,d in srcrows if t==T)
    bm=stem(g,srcid,p)+'_BM'
    assert gx.info(source[bm])==(128,128,12)
    images={target+'_BM':nxtex(source[bm])}
    def index(key):return list(images).index(key)+1
    records=[]
    for i,(old,w,a,e) in enumerate(mh3mats(srcrows)):
        assert old==m['material_names'][i]
        new=old.replace(str(srcid),str(dst))
        assert len(new)==len(old) and new!=old
        put('<128s',converted,m['offsets']['materials']+i*128,new.encode())
        sphere=0
        if '_skin_' in old:
            assert not e and a.endswith(g+'_skin_BM')
            images[a]=next(d for k,t,d in arc(armor(g,342,'body')) if t==T and k==a)
            main=spec=index(a)
        else:
            assert a==bm
            main=spec=1
            if e:
                assert e.endswith('env_p016_BM')
                env=target+'_env_p016_BM'
                images[env]=nxtex(source[e])
                sphere=index(env)
                gloss=tex.decode(images[target+'_BM']).copy()
                gloss[:,:,:3]=gloss[:,:,3:4]
                gloss[:,:,3]=255
                images[target+'_BM+A']=tex.encode_gu(gloss,'bc4')
                spec=index(target+'_BM+A')
        records.append(material(new,w,e,main,sphere,spec))
    nm=len(records)
    assert nm==len(m['material_names'])
    mat=28+76*len(images)
    start=mat+60*nm
    for w,block in records:
        w[13]=start
        start+=len(block)
    mrl=pack('<4s6I',b'MRL\0',34,nm,len(images),0xb2d34c60,28,mat)
    mrl+=b''.join(pack('<3I64s',T,0,0,k.encode()) for k in images)
    mrl+=b''.join(pack('<15I',*w)for w,b in records)+b''.join(b for w,b in records)
    assert len(mrl)==start
    result=[(k,T,d)for k,d in images.items()]+[(target,L,mrl),(target,M,bytes(converted))]
    if p=='helm':
        result.append((target,regear.XFS,regear.face_visible(one(template,regear.XFS))))
    data=build(result,9)
    assert read(data)==(17,result)
    return data

def make():
    for k,h in ORIGINALS.items():assert sha(file(k))==h,k
    output={wp(32):fix_pair(file(wp(32))),TUNDRA:redirect_armor(file(TUNDRA))}
    for g,a,b,p in families():output[armor(g,b,p)]=lucent(g,a,b,p)
    assert len(output)==22
    OUT.mkdir(exist_ok=True)
    manifest={}
    with ZipFile(OUT/PATCH,'w') as z:
        for k,d in sorted(output.items()):
            entry=ZipInfo(root+k,(2026,12,28,0,0,0))
            entry.external_attr=0o100644<<16
            z.writestr(entry,d,compress_type=ZIP_DEFLATED,compresslevel=9)
            manifest[root+k]=dict(before=ORIGINALS.get(k),after=sha(d),size=len(d))
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(OUT/PATCH, (OUT/PATCH).stat().st_size,'bytes')
if __name__=='__main__':make()
