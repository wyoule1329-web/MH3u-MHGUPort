"""Ludroth Z armor. Keep the Cafe material split and alpha semantics."""
from equip import *
import inspect
exec(inspect.getsource(le).replace("28,32,36","28,32,36,44"))
import xfs
from functools import lru_cache

def crc(n):
    return zlib.crc32(n.encode())^0xffffffff

@lru_cache(None)
def stock(sex,part):
    return list(arc((gu/f'arc/player/com/{sex}/533/{part}.arc').read_bytes()))

def one(rows,kind,end=''):
    out,=[d for n,t,d in rows if t==kind and n.endswith(end)]
    return out

def model(data,src,target):
    d=bytearray(le(data))
    m=mod.parse(d)
    # This port does not have GU cloth controllers for these decorations.
    # Bind the dependent vertices to the nearest animated player ancestor
    # before generating both regular and edge geometry and their envelopes.
    bones=m['bone_list']
    assert m['skins']==1
    pal=128+152*len(bones)+256+4
    for j,i in enumerate(m['skin_list'][0]):
        if bones[i]['index']<20:continue
        while bones[i]['index']>=20:
            i=bones[i]['parent']
        assert bones[i]['index']==4
        d[pal+j]=i
    a=m['offsets']['materials']
    for j,name in enumerate(m['material_names']):
        new=name.replace(src,target)
        assert len(new)==len(name) and name!=new
        d[a+128*j:a+128*j+len(name)]=new.encode()
    return mod4u2gu.convert(bytes(d),edges=True)

def shader(sex,role_):
    # Use real opaque donor programs for opaque cloth and dye. Disabling
    # just the cutoff flag still leaves FTransparencyAlpha in the block.
    part,key={'plain':('arm','_'),'tint':('arm','_sym_'),
              'skin':('body','_skin_'),'env':('body','_env_'),
              'cut':('body','_'),'cut_tint':('body','_syma_')}[role_]
    rows=stock(sex,part)
    key=f'{sex}_{part}533{key}'
    name,=[k for k in mod.parse(one(rows,MOD))['material_names'] if k.endswith(key)]
    d=one(rows,MRL)
    o,=[i for i in range(f.u(d,24),f.u(d,24)+f.u(d,8)*60,60) if f.u(d,i+4)==crc(name)]
    words=list(struct.unpack_from('<15I',d,o))
    assert words[12]==0
    block=bytearray(d[words[13]:words[13]+words[2]])
    return words,block

def create(source,tpl,number):
    cf=list(cafe_arc(CAFE/source))
    sex=tpl.split('/')[-3]
    part=Path(tpl).stem
    src=source.split('/')[-2][-3:]
    stem=f'player/mod/{sex}/pl{number}/{sex}_{part}{number}'
    d=one(cf,MRL)
    nm,nt,_,to,mo=struct.unpack_from('>5I',d,8)
    assert d[:4]==b'\0LRM'
    def path(i):
        assert 0<i<=nt
        k=to+(i-1)*76
        assert struct.unpack_from('>I',d,k)[0]==TEX
        return f.cstr(d,k+12).replace('\\','/')
    md=one(cf,MOD)
    names=mod.parse(le(md))['material_names']
    converted=model(md,src,str(number))
    dst=mod.parse(converted)['material_names']
    assert len(dst)==len(names)<=nm
    matches={crc(n):v for n,v in zip(names,dst)}
    images={}
    def add(key,payload):
        if key not in images:images[key]=payload()
        return list(images).index(key)+1
    def cfimage(name):
        return cafe_tex(one(cf,TEX,name))
    armor=cfimage(next(n for n,t,_ in cf if t==TEX and '/common/' not in n))
    assert armor.shape==(128,128,4)
    body=stock(sex,'body')
    def color(cut):
        a=armor.copy()
        if not cut:a[:,:,3]=255
        return encode(one(body,TEX,f'{sex}_body533_BM'),a)
    def gloss():
        a=np.repeat(armor[:,:,3:],4,axis=2);a[:,:,3]=255
        return encode(one(body,TEX,'_BM+A'),a)
    records=[];blocks=[]
    for i in range(nm):
        old=struct.unpack_from('>15I',d,mo+60*i)
        if old[1] not in matches:continue
        name=matches[old[1]]
        # Cafe MRL v32 texture descriptors (tAlbedoMap, tExtendMap).
        slots={tag:v for _,v,tag in struct.iter_unpack('>3I',d[old[13]:old[13]+96])}
        diffuse=path(slots[0xcd06f189])
        env=slots[0xe88e618a]
        cut=bool(old[7]&8)
        assert cut==name.startswith('XfBA')
        if '_skin_' in name:
            assert diffuse.endswith(sex+'_skin_BM') and not env and not cut
            main=spec=add(diffuse,lambda:one(body,TEX,diffuse))
            kind='skin'
        else:
            assert diffuse==stem.replace(str(number),src)+'_BM'
            main=add(stem+('_cut_BM' if cut else '_BM'),lambda:color(cut))
            spec=main
            if env:
                ref=path(env)
                suffix=ref.split('/')[-1]
                sphere=add(stem+'_'+suffix,lambda:encode(one(body,TEX,'env_p016_BM'),cfimage(ref)))
                spec=add(stem+'_BM+A',gloss)
                kind='env'
            elif '_sym' in name:kind='cut_tint' if cut else 'tint'
            else:kind='cut' if cut else 'plain'
        w,block=shader(sex,kind)
        w[1]=crc(name)
        if old[5]==0x5342a0e0: # female helms use a depth offset of 12
            w[5]=(crc('RSMeshBias12')&0xfffff)<<12 | 0x1ce
            w[7]=(w[7]&~0xf0000)|0xc0000
        elif old[5]!=0x108cf0d4:print("state",stem,hex(old[5]),name)
        if cut:
            w[7]=(w[7]&~0xff00)|0x1000000|((old[7]>>16&255)<<8)
        else:assert not w[7]&0x1000000
        for off in range(0,12*(w[6]&4095),12):
            a,v,tag=struct.unpack_from('<III',block,off)
            if a&15==3:
                # Albedo, sphere and specular texture indices are 1-based.
                if a==0x371dcdc3:idx=main
                elif a==0x382dcdc3:assert env;idx=sphere
                else:assert a==0x385dcdc3;idx=spec
                struct.pack_into('<I',block,off+4,idx)
            elif a&15==0 and v in (0x171dd572,0x8e54a573):
                struct.pack_into('<I',block,off+4,0x8e54a573 if cut else 0x171dd572)
        records.append(w);blocks.append(block)
    nm=len(records)
    assert nm==len(dst)
    mat=28+len(images)*76
    hdr=struct.pack('<4s6I',b'MRL\0',34,nm,len(images),0xb2d34c60,28,mat)
    start=mat+60*nm
    for words,block in zip(records,blocks):
        words[13]=start
        start+=len(block)
    assert all(len(n)<64 for n in images)
    matdata=hdr+b''.join(struct.pack('<3I64s',TEX,0,0,n.replace('/','\\').encode())for n in images)
    matdata+=b''.join(struct.pack('<15I',*w)for w in records)+b''.join(blocks)
    assert len(matdata)==start
    entries=[(n,TEX,b)for n,b in images.items()]+[(stem,MRL,matdata),(stem,MOD,converted)]
    if part=='helm':
        hair=one(stock(sex,part),0x66c89ed2)
        if sex=='m' and number==543:
            root=xfs.parse(hair)
            for flags in root['InfoList']['mpArray']:
                flags['mDispFlag0']&=0xfc00
            hair=xfs.build(hair,root)
        entries.append((stem,0x66c89ed2,hair))
    return NX+tpl.replace('533',str(number)),pack(entries)
