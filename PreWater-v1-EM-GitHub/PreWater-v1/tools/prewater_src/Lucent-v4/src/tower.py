"""Night Tower, Wii U m25 (internal m13a01n) to Switch. See BUILD.md."""
import struct,zlib
import numpy as np
import port,tex,sbc
from port import NX
MOD=0x58a15856
MRL=0x2749c8a8
TEX=0x241f5deb
STAGE=NX+'arc/stage/m39d/'
COMMON=NX+'loc/arc/stage/map_com/m39.arc'
OFFSET=np.array([10000.,0.611889,9600.],np.float32)
namehash=lambda name:zlib.crc32(name.encode('ascii'))^0xffffffff
def source(rows,kind):return next(b for n,t,b in rows if t==kind)
CAMP_OFFSET=np.array([10000.,0.,11400.],np.float32)
def materials(d,camp=False):
    magic,version,nm,nt,_,to,mo=struct.unpack_from('>4s6I',d)
    assert magic==b'\0LRM' and version==32 and (nt,nm)==((22,37) if camp else (20,53))
    paths=[d[o+12:o+76].split(b'\0')[0].decode().replace('\\','/') for o in range(to,mo,76)]
    out={}
    for i in range(nm):
        w=struct.unpack_from('>15I',d,mo+60*i)
        a,v,k=struct.unpack_from('>III',d,w[13]+24)
        if camp and not (a>>28==3 and 0<v<=nt):continue
        assert a>>28==3 and 0<v<=nt
        out[w[1]]=paths[v-1]
    return out

def meshes(d,refs,camp=False):
    magic,ver,nb,nm,ma,nv,ni,ne,vbs,nt,ng,sk,ob,og,om,ox,ov,oi=struct.unpack_from('>4s4H13I',d)
    assert (magic,ver,nm,ma,nv,ni,ng)==((b'\0DOM',230,57,37,15316,44457,1) if camp else (b'\0DOM',230,105,53,20317,62172,1))
    names=[d[om+i*128:om+i*128+128].split(b'\0')[0].decode() for i in range(ma)]
    for i in range(nm):
        m=struct.unpack_from('>HHIIIIIIIIBBHHHI',d,ox+i*48)
        if camp and m[6]==0x82917009:
            assert m[1]==3 and m[2]>>8&4095==34
            continue
        assert m[6]==0x59dc400b and m[8]%3==0
        mat=m[2]>>8&4095
        name=names[mat]
        path=refs[namehash(name)]
        v=np.frombuffer(d,'u1',m[1]*28,ov+m[5]+28*m[4]).reshape(-1,28)
        idx=np.frombuffer(d,'>u2',m[8],oi+m[7]*2).astype(int)-m[4]
        assert idx.min()>=0 and idx.max()<m[1]
        p=v[:,:12].copy().view('>f4').astype('<f4')-(CAMP_OFFSET if camp else OFFSET)
        uv=v[:,16:24].copy().view('>f4').astype('<f4')
        normal=v[:,12:15].view('i1').astype(float)
        colors=v[:,24:].copy()
        # The GU background normally ends at about 20,000. Fit the far
        # horizon radially, preserving viewing angles. Playable vertices
        # use the same rigid translation as collision, without scaling.
        r=np.linalg.norm(p,axis=1)
        far=r>8000
        p[far]*=((8000+13200*(1-np.exp(-(r[far]-8000)/32000)))/r[far])[:,None]
        sky=mat in (0,1,2,3,4,5,6,44,45,46,47,48,49,50,51,52)
        if camp:sky=mat<=12 or mat>=35
        if not sky:
            colors[:,:3]=np.clip(colors[:,:3]*[1.01,1.15,1.39]+[9,11,15],0,150)
        # Source alpha states in Cafe do not match GU. Use the GU stage
        # opaque and translucent passes and bake the sky layer strength.
        blend=mat in (0,1,3,4,6,44,45,46,47,48,49,50,51)
        if camp:blend=mat in (0,1,2,3,4,5,6,7,10,11,12,15,16,18,19,20,21,22,30,35,36)
        if 'GSM_HQ' in path:
            blend=True
            colors[:,:3]=127
        # Very dark stars and additive sky sheets on Cafe. A normal
        # alpha pass needs a lower weight to prevent dark seams.
        if camp and mat in (0,1,2,3,4,5,11,35):
            colors[:,3]=(colors[:,3]*.26).astype('u1')
        if mat==44:colors[:,3]=colors[:,3]//7
        if mat in (3,4,48,49,50,51):
            colors[:,3]=(colors[:,3]*0.64).astype('u1')
        if not blend:colors[:,3]=255
        yield sky,name,path,blend,p,normal,uv,colors,idx

def encode_mesh(p,n,uv,col):
    a=np.zeros((len(p),24),'u1')
    a[:,:12]=p.astype('<f4').view('u1').reshape(-1,12)
    n/=np.maximum(1,np.linalg.norm(n,axis=1,keepdims=True))
    q=np.rint((n+1)*511.5).astype('<u4')
    packed=q[:,0]|(q[:,1]<<10)|(q[:,2]<<20)|np.uint32(3<<30)
    a[:,12:16]=packed.view('u1').reshape(-1,4)
    uv[:,1]=1-uv[:,1]
    a[:,16:20]=uv.astype('<f2').view('u1').reshape(-1,4)
    a[:,20:]=col
    return a.tobytes()

def bounds(p):
    lo,hi=p.min(0),p.max(0)
    c=(lo+hi)*.5
    return struct.pack('<12f',*c,np.linalg.norm(hi-lo)*.5,*lo,0,*hi,0)
def envelope(p):
    lo,hi=p.min(0),p.max(0)
    return bytes(16)+bounds(p)+struct.pack('<20f',1,0,0,0,0,1,0,0,0,0,1,0,*((hi+lo)*.5),1,*((hi-lo)*.5),0)
def model(rows,donor):
    vb=bytearray();ib=bytearray();descs=[];env=[];mats={}
    nv=ni=0
    for sky,name,path,blend,p,n,uv,col,idx in rows:
        mi=mats.setdefault((name,path,blend),len(mats))
        num=len(p)
        assert nv+num<65535
        tri=idx.reshape(-1,3)
        inds=np.full((len(tri),4),0xffff,'<u2')
        inds[:,:3]=tri+nv
        # GU uses restarted strips; a restart after each independent
        # triangle also prevents seams between adjacent Cafe lists.
        vb.extend(encode_mesh(p,n,uv,col))
        ib.extend(inds.tobytes())
        env.append(envelope(p))
        alpha=6 if blend else 0
        descs.append(struct.pack('<HHIIIIIIIIBBHHHI',0xe5c5,num,0xff000000|(mi<<12),
                    0x04180001|(alpha<<8),nv,0,0x207d603b,ni,inds.size-1,0,0,1,len(descs)+1,nv,nv+num-1,0))
        nv+=num;ni+=inds.size
    nm=len(descs)
    names=b''.join(struct.pack('<128s',key[0].encode()) for key in mats)
    ball=bounds(np.concatenate([x[4] for x in rows]))
    groups=donor[132:148]+ball[:16]
    om=132+len(groups);ox=om+len(names);ov=ox+192*nm;oi=ov+len(vb)
    hdr=struct.pack('<4s4H13I',b'MOD\0',212,0,nm,len(mats),nv,ni,ni//4,len(vb),0,1,0,132,om,ox,ov,oi,oi+len(ib))
    hdr+=ball+donor[112:128]+struct.pack('<I',nm)
    assert len(hdr)==132
    d=hdr+groups+names+b''.join(descs)+b''.join(env)+vb+ib+bytes(4)
    assert len(d)==oi+len(ib)+4
    return d,list(mats)

def library(gu,mats,durations):
    mo=struct.unpack_from('<I',gu,24)[0]
    paths=list(dict.fromkeys(p for _,p,_ in mats))
    texrows=b''.join(struct.pack('<3I64s',TEX,0,0,p.replace('/','\\').encode()) for p in paths)
    out=struct.pack('<4s6I',b'MRL\0',34,len(mats),len(paths),0xb2d34c60,28,28+len(texrows))+texrows
    entries=bytearray();blocks=bytearray()
    tail=bytearray()
    end=len(out)+860*len(mats)
    for name,path,blend in mats:
        fog='GSM_HQ' in path and namehash(name) in durations
        donor=9 if fog else (2 if blend else 0)
        w=list(struct.unpack_from('<15I',gu,mo+60*donor))
        if blend:
            # GU BSBlendAlpha. The old additive donor brightened the
            # rectangle behind the entire card, even in dark areas.
            assert w[3]==0xd3b1d18e
            w[3]=0x23baf188
        assert w[2]==800 and w[12]==(92 if fog else 0)
        b=bytearray(gu[w[13]:w[13]+w[2]])
        assert b[120]&15==3
        struct.pack_into('<I',b,124,1+paths.index(path))
        w[1]=namehash(name)
        w[13]=len(out)+60*len(mats)+len(blocks)
        if fog:
            # GU's own animated cloud material. Keep the original
            # period of each Cafe mist layer and loop one UV tile.
            anim=bytearray(gu[w[14]:w[14]+w[12]])
            for offset in (8,68):
                assert struct.unpack_from('<I',anim,offset)[0]==1500
                struct.pack_into('<I',anim,offset,durations[namehash(name)])
            tail.extend(bytes(-(end+len(tail))%16))
            w[14]=end+len(tail)
            tail.extend(anim)
        else:w[14]=0
        entries+=struct.pack('<15I',*w)
        blocks.extend(b)
    return out+entries+blocks+tail

def lighting(d,primary):
    b=bytearray(d)
    ver,n,_,_,_,stro=struct.unpack_from('<HHIIII',b,4)
    assert ver==22
    fog=False
    for i in range(n):
        t,_,nm,_,_,_,_,o=struct.unpack_from('<8I',b,24+32*i)
        key=d[stro+nm:].split(b'\0')[0]
        if not t>>16:continue
        if key==b'mDensity' and primary:
            fog=True
            struct.pack_into('<f',b,o,.275)
        if key in (b'mStart',b'mEnd') and primary and fog:
            struct.pack_into('<f',b,o,1600. if key==b'mStart' else 12800.)
            if key==b'mEnd':fog=False
        if (t&255)==8 and key in (b'mColor',b'mRevColor'):
            for j in range(t>>16):
                c=np.frombuffer(b,'<f4',3,o+j*16)
                if fog:c[:]=[.065,.108,.195]
                else:c[:]*=[.67,.79,1.02]
    return bytes(b)

def mist_texture(n,d):
    import addrlib
    assert d[13]==3
    hdr=int.from_bytes(d[8:12],'big')
    assert (hdr>>13&8191,hdr&8191)==(128,128)
    s=addrlib.getSurfaceInfo(0x1a,128,128,1,1,4,0,0)
    q=addrlib.deswizzle(128,128,1,0x1a,0,1,s.tileMode,0,s.pitch,s.bpp,0,0,d[16:])
    rgba=np.frombuffer(q,np.uint8,count=65536).reshape(128,128,4).copy()
    alpha=rgba[:,:,3].copy()
    density=rgba[:,:,0].astype(float)
    rgba[:,:,:3]=[179,203,234]
    rgba[:,:,3]=np.clip((density-115)*1.18,3,90) if 'kiri02' in n else alpha*.57
    return rgba

def scene(cafe,base,arena=None,*,read,skydata):
    import repair
    camp=arena is not None
    from build import cafe_arc,cafe_tex,pack
    src=list(cafe_arc(cafe/('arc/stage/m25/m25a00.arc' if camp else 'arc/stage/m25/m25a01.arc')))
    dst=list(port.arc(base))
    rows=list(meshes(source(src,MOD),materials(source(src,MRL),camp),camp))
    rows=[m for m in rows if not m[0]]
    skyrow=repair.dome()
    rows.append(skyrow)
    extra={skyrow[2]:skydata}
    if camp:
        props,textures=repair.camp_props(read)
        rows.extend(props)
        extra.update(textures)
    else:
        low=repair.mist_layer()
        rows.append(low)
    texnames={path for _,_,path,*_ in rows}
    d=source(src,MRL)
    mo=struct.unpack_from('>I',d,24)[0]
    durations={}
    for i in range(struct.unpack_from('>I',d,8)[0]):
        w=struct.unpack_from('>15I',d,mo+60*i)
        if w[12]:durations[w[1]]=struct.unpack_from('>I',d,w[14]+8)[0]
    if not camp:durations[namehash(low[1])]=2150
    cooked={}
    for sky in ((False,) if camp else (False,True)):
        models=[m for m in rows if camp or m[0]==sky]
        models.sort(key=lambda m:m[3])
        donor=next(d for n,t,d in dst if t==MOD and (camp or n.endswith('a00')==sky))
        obj,mats=model(models,donor)
        cooked[sky]={MOD:obj,MRL:library(source(port.arc(arena) if camp else dst,MRL),mats,durations)}
        print('Tower',('sky' if sky else 'arena'),len(models),'meshes',len(mats),'materials',sum(len(m[-1])//3 for m in models),'triangles')
    out=[(k,TEX,v) for k,v in extra.items()]
    for n,t,d in src:
        if t!=TEX or n not in texnames:continue
        a=mist_texture(n,d) if 'GSM_HQ' in n else cafe_tex(d)
        if 'moon01' in n:
            a[:,:,:3]=np.clip(a[:,:,:3].astype(float)*[1.43,1.50,1.59],0,255)
        out.append((n,t,tex.encode_gu(a,'bc1' if d[13]==11 else 'bc3')))
    assert {n for n,_,_ in out}==texnames
    for n,t,d in dst:
        if t==TEX:continue
        if t in (MOD,MRL):d=cooked[not camp and n.endswith('a00')][t]
        if d[:4]==b'SDL\0':d=lighting(d,n.endswith('-f'))
        out.append((n,t,d))
    return pack(out)

def collision(gu,cafe,iswall,shell,camp=False):
    delta=CAMP_OFFSET if camp else OFFSET
    """Replace the permanent part. Keep the working smashable part IDs and
    leaf topology. Rebuild the broad phase after translating the arena."""
    s=sbc.parse(gu)
    p=s['parts'][0]
    assert p['id']==0 and p['pairs'][::2]==(0,0,0)
    parts,ng,na,nb,nc=struct.unpack_from('>HHIII',cafe,16)
    assert (parts,ng)==(1,6 if camp else 2) and cafe[4:8]==bytes.fromhex('77df43d8')
    o=0xa4+28*na
    assert cafe[o:o+4]==b'CHVB' and struct.unpack_from('>I',cafe,o+48)[0]==1
    o+=176
    # Translate the two ground attributes to outer apron / arena stone.
    # Use the host's boundary wall and projectile wall attributes.
    groups=(2,2) if shell else (4,0)
    if camp:groups=(3,0,2,1,1,3) if iswall else (1,1,1,1,1,0)
    assert max(groups)<s['nG']
    tris=bytearray()
    for i in range(nb):
        a,b,c,x,y,z,g,_,edges,_=struct.unpack_from('>3f4HI4sI',cafe,o+i*32)
        assert max(x,y,z)<nc
        tris.extend(struct.pack('<3f4HI4sI',a,b,c,x,y,z,groups[g],0,edges,0))
    o+=nb*32
    v=np.frombuffer(cafe,'>f4',nc*4,o).reshape(-1,4).astype('<f4')
    v[:,:3]-=delta;v[:,3]=0
    o+=nc*16+ng*32
    polys=bytearray()
    seen=[]
    for i in range(na):
        x,y,order,g=struct.unpack_from('>HH4sH',cafe,o+10*i)
        for j in [x,y]:
            if j==65535:continue
            assert j<nb and struct.unpack_from('<H',tris,32*j+18)[0]==groups[g]
            seen.append(j)
        polys.extend(struct.pack('<HH4sH',x,y,order,groups[g]))
    assert cafe[o+10*na:o+10*na+4]==b'ocrg' and sorted(seen)==list(range(nb))
    old=p['pairs'][1::2]
    for key,size,data,count in zip(('polys','tris','verts'),(10,32,16),(polys,tris,v.tobytes()),old):
        s[key]=bytes(data)+s[key][size*count:]
    for j,new in enumerate((na,nb,nc)):
        k=['nA','nB','nC'][j]
        s[k]+=new-old[j]
        for other in s['parts'][1:]:
            a=list(other['pairs']);a[j*2]+=new-old[j];other['pairs']=tuple(a)
    p['pairs']=(0,na,0,nb,0,nc)
    p['bbox']=np.stack([v.min(0),v.max(0)]).astype('<f4').tobytes()
    allboxes=np.stack([np.frombuffer(p0['bbox'],'<f4').reshape(2,4) for p0 in s['parts']])
    bbox=np.stack((allboxes[:,0].min(0),allboxes[:,1].max(0)))
    s['bbox']=bbox.astype('<f4').tobytes()
    tree=bytearray(s['bvh']['raw'])
    tree[16:48]=s['bbox']
    def refresh(i):
        pos=64+112*i
        mask=tree[pos]
        slots=struct.unpack_from('<4H',tree,pos+4)
        box=np.frombuffer(tree,'<f4',24,pos+16).reshape(6,4)
        children=[]
        for j,idx in enumerate(slots):
            if mask&(16<<j): sub=allboxes[idx,:,:3]
            elif mask&(1<<j):sub=refresh(idx)
            else:continue
            box[:,j]=sub.reshape(-1)
            children.append(sub)
        lo,hi=np.stack(children).transpose(1,0,2)
        return np.stack((lo.min(0),hi.max(0)))
    assert np.allclose(refresh(0),bbox[:,:3])
    s['bvh']['raw']=tree
    s['aabb']=sbc.build_aabbs(s)
    orig=np.frombuffer(cafe,'>f4',na*7,0xa4).reshape(-1,7)
    new=np.frombuffer(s['aabb'],'<f4',na*7).reshape(-1,7)
    for k in (0,4):assert np.allclose(orig[:,k:k+3]-delta,new[:,k:k+3],atol=.003)
    s['grids'][0]=sbc.build_grid(s,0,*sbc.grid_dims(p['bbox'],300))
    out=sbc.write_gu(s)
    rebuilt=sbc.parse(out)
    assert sbc.write_gu(rebuilt)==out and sbc.grid_mem(rebuilt)==rebuilt['gridmem']
    for i,g in enumerate(rebuilt['grids']):
        assert sbc.build_grid(rebuilt,i,g['nx'],g['nz'])['raw']==g['raw']
    return out

def common(cafe,read):
    from build import pack,cafe_arc
    src={n.split('/')[-1]:b for n,t,b in cafe_arc(cafe/'arc/stage/m25/m25.arc')}
    out=[]
    changes=0
    base=list(port.arc(read(COMMON.replace('39.arc','34.arc'))))
    for n,t,d in base:
        if t==sbc.T_SBC and 'm18a00d-a-' in n:
            if n.endswith('-cam'):
                d=next(b for key,_,b in base if key.endswith('m18a01d-a-cam'))
            else:
                key=n.split('/')[-1].replace('m18','m13').removesuffix('-shell')
                d=collision(d,src[key],key.endswith('w00'),n.endswith('-shell'),True)
                changes+=1
        if n.endswith('m18a00d-info'):
            assert len(d)==116 and d[:4]==b'SIS\0'
            d=bytearray(d)
            struct.pack_into('<3f',d,8,-252.,1.,164.)
            struct.pack_into('<3f',d,32,-2550.,1.,-440.)
            struct.pack_into('<H',d,46,0x4000)
            struct.pack_into('<3f',d,64,950.,-40.,990.)
            struct.pack_into('<2f',d,80,465.,1000.)
            struct.pack_into('<3f',d,96,-252.,7.,164.)
            struct.pack_into('<H',d,110,0x2500)
        if t==sbc.T_SBC and 'm18a01d-a-' in n and not n.endswith('-cam'):
            key=n.split('/')[-1].replace('m18','m13').removesuffix('-shell')
            d=collision(d,src[key],key.endswith('w00'),n.endswith('-shell'))
            changes+=1
        if t==0x6ff78212 and n=='stage/m18d/m18d':
            assert len(d)==48
            d=bytearray(d)
            struct.pack_into('<ii',d,8,0,-8800)
            struct.pack_into('<3h',d,20,-1000,1,0)
            struct.pack_into('<ii',d,28,0,3000)
        if n.endswith('m18a01d-info'):
            assert len(d)==60 and d[:4]==b'SIS\0'
            d=bytearray(d)
            # Keep arrival slot and angle; clear placement on the east side.
            struct.pack_into('<3f',d,40,4320.,5.,-650.)
        out.append((n,t,d))
    assert changes==8
    return pack(out)

def hud(cafe,read):
    from build import LANGS,cafe_arc,cafe_tex,pack,encode,resize
    # UI bank 21 is td_map_m13n_ID. The archive and stage numbering differ.
    a=cafe_tex(next(b for n,t,b in cafe_arc(cafe/'arc/ID/map/ID_map_21.arc') if n.endswith('td_map_m13n_ID')))
    assert a.shape==(512,512,4)
    # Map centre is about (245,281) on the 512x512 sheet. Keep the digit
    # clear of the arena and put the east arrival within the map outline.
    tile=a[217:345,181:309].copy()
    tile[:22,52:80]=0
    tile[:53,:12]=0
    area=resize(tile,256,256)
    area[14:54,16:36]=resize(a[229:269,173:193],20,40)
    ct=a[124:252,181:309].copy()
    ct[85:]=0
    camp=resize(ct,256,256)
    whole=resize(a[137:377,125:365],256,256)
    def patch(src,key,img):
        result=[];count=0
        for n,t,b in port.arc(src):
            if t==TEX and n.endswith(key):
                b=encode(b,img);count+=1
            result.append((n,t,b))
        assert count==1
        return pack(result)
    out={}
    for lang in LANGS:
        ui=NX+lang+'/arc/stage/mapUI/m34d/a0'
        world=NX+lang+'/arc/stage/map_com/m34_'+lang+'.arc'
        for i in range(2):
            old=ui+str(i)+'_ui_'+lang+'.arc'
            b=read(old)
            out[old.replace('m34','m39')]=patch(b,'HD_m18a01dn_BM_NOMIP',area) if i else patch(b,'HD_m18a00dn_BM_NOMIP',camp)
        out[world.replace('m34','m39')]=patch(read(world),'HD_map_18dn_BM_NOMIP',whole)
    return out
