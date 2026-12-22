"""Read the Wii U armor/weapon asset IDs from the retail gear tables.
Convert Cafe float skin streams, palettes and triangle lists to GU.
"""
from venom import *
import mod4u2gu,re,json,zlib
ARM=[541,542,543,544]
MODEL={(1,1):133,(2,1):123,(7,0):102,(7,1):115,(10,0):102,(10,1):103}
SRC={(1,1):50,(2,1):47,(7,0):14,(7,1):18,(10,0):29,(10,1):30}
TPL={(1,1):29,(2,1):7,(7,0):101,(7,1):6,(10,0):2,(10,1):2}
PART=['helm','body','arm','wst','leg']
def ptable(b,i):return struct.unpack_from('>I',b,i)[0]-0x10000000+0xde4360
def equip_paths():
    b=ELF.read_bytes()
    for i,(k,idx) in enumerate(zip([4,0,1,2,3],[219,223,216,220,222])):
        part=PART[i]
        for j in range(4):
            pos=ptable(b,0xf05be8+k*4)+24*(idx+(j//2)*14+j%2)
            for g,sex in enumerate('mf'):
                src=b[pos+2+g]
                assert src==[171,172,165,166][j]
                yield f'arc/player/mod/{sex}/pl{src}/{sex}_{part}{src}.arc',f'arc/player/com/{sex}/533/{part}.arc',533,ARM[j]
    for k,recipes in LINES.items():
        for j,_,_,idx,_ in recipes:
            model=MODEL[k,j];tpl=TPL[k,j]
            pos=ptable(b,0xf02d5c+k*4);step=100 if k==10 else 28
            src=struct.unpack_from('>H',b,pos+step*idx)[0]
            assert src==SRC[k,j]==struct.unpack_from('>H',b,pos+step*(idx+1))[0]
            yield f'arc/weapon/mod/w{k:02}/w{k:02}_{src:02}.arc',f'arc/weapon/w{k:02}/{tpl:03}.arc',tpl,model
def le(d):
    # Build the endian-neutral E6 stream used by the DE model converter.
    head=struct.unpack_from('>4s4H13I',d)
    _,ver,nb,nm,nt=head[:5]
    ob,og,om,ox,ov,oi=head[-6:]
    assert ver==230 and ob==128
    out=bytearray(d[:oi]);ib=bytearray()
    struct.pack_into('<4s4H13I',out,0,b'MOD\0',*head[1:])
    def words(o,size):
        out[o:o+size]=np.frombuffer(d,'>u4',size//4,o).astype('<u4').tobytes()
    words(64,60)
    for i in range(nb):words(ob+24*i+4,20)
    words(ob+24*nb,128*nb)
    for i in range(ob+152*nb+256,og,28):words(i,4)
    words(og,om-og)
    words(ox+48*nm,4)
    for i in range(nm):
        off=ox+48*i
        fmt='HHIIIIIIIIBBHHHI'
        row=list(struct.unpack_from('>'+fmt,d,off))
        # Cafe already tags its silhouette-only meshes with the GU
        # proxy code. Feed its 3DS equivalent to the E6 converter.
        if row[0]==0xe4c0:row[0]=0xe6c8
        flags=row[3];st=flags>>8&255
        assert st in (28,32,36) and row[8]%3==0
        x=ov+row[5]+row[4]*st
        v=np.frombuffer(out,'u1',st*row[1],x).reshape(-1,st)
        for k in (0,4,8,16,20):v[:,k:k+4]=v[:,k:k+4][:,::-1].copy()
        ix=np.frombuffer(d,'>u2',row[8],oi+row[7]*2).astype('int32')
        assert ix.min()>=row[4] and ix.max()<row[4]+row[1]
        tri=ix.reshape(-1,3)
        idx=np.column_stack((tri,np.full(len(tri),65535))).astype('<u2').ravel()[:-1]
        row[2]=((row[2]>>20)&4095)|((row[2]>>8&4095)<<12)|0xff000000
        row[3]=1|((flags>>24&31)<<3)|((flags>>16&255)<<8)|(st<<16)|(4<<24)
        row[7]=len(ib)//2;row[8]=len(idx);ib.extend(idx.tobytes())
        row[10]=row[11];row[11]=0;row[12]=i+1
        row[13]=row[4];row[14]=row[4]+row[1]-1;row[15]=0
        struct.pack_into('<'+fmt,out,off,*row)
    struct.pack_into('<I',out,16,len(ib)//2)
    return bytes(out)+ib
def role(n):
    if '_skin' in n:return 'skin'
    if '_sym' in n:return 'tint'
    if '_env' in n:return 'env'
    if '_add' in n or '_emi' in n:return 'extra'
    if 'XfBA' in n:return 'mask'
    return 'base'
def transplant(d,template,opaque):
    new=mod4u2gu.convert(le(d),edges=True)
    m=mod.parse(new);don=mod.parse(template)
    names=don['material_names'];slots={}
    for i,n in enumerate(names):slots.setdefault(role(n),i)
    def assign(n):
        return next(slots[k]for k in [role(n),'base','mask','env','tint']if k in slots)
    mats=[assign(n) for n in m['material_names']]
    opaque.update(zlib.crc32(names[slot].encode())^0xffffffff for src,slot in zip(m['material_names'],mats)if not src.startswith('XfBA'))
    su=m['offsets']['materials'];sx=m['offsets']['meshes']
    a=don['offsets']['materials'];z=don['offsets']['meshes']
    out=bytearray(new[:su]+template[a:z]+new[sx:])
    diff=(z-a)-(sx-su)
    struct.pack_into('<H',out,10,len(names))
    for off in [48,52,56,60]:struct.pack_into('<I',out,off,f.u(new,off)+diff)
    for i,x in enumerate(m['mesh_list']):
        o=sx+diff+i*48+4
        struct.pack_into('<I',out,o,(f.u(out,o)&0xff000fff)|(mats[x['material']]<<12))
    result=bytes(out);parsed=mod.parse(result)
    assert parsed['material_names']==names and len(out)==parsed['dataEnd']+4
    assert all(x['material']<len(names) for x in parsed['mesh_list'])
    return result
def buildasset(source,tpl,old,model):
    if model in (543,544):
        from ludroth import create
        return create(source,tpl,model)
    cf=list(cafe_arc(CAFE/source))
    name=f'{old:03}';target=f'{model:03}'
    orig=(gu/tpl).read_bytes() if (gu/tpl).exists() else read(tpl)
    mods={n.split('/')[-1][:-3]:d for n,t,d in cf if t==MOD}
    img=cafe_tex(next(d for n,t,d in cf if t==TEX and n.endswith('_BM') and 'common/' not in n))
    result=[];opaque={}
    for n,t,d in arc(orig):
        if t==MOD:
            label=n.split('/')[-1][:-3]
            d=transplant(mods.pop(label),d,opaque.setdefault(n.replace(name,target),set()))
        elif t==TEX and 'common/' not in n:
            a=tex.parse(d)
            # Alpha is a separate shader mask, not coverage.
            from PIL import Image
            pic=np.stack([np.asarray(Image.fromarray(ch).resize((a['width'],a['height']),Image.Resampling.LANCZOS))for ch in img.transpose(2,0,1)],axis=2)
            if n.endswith('_BM+A'):
                pic=np.repeat(pic[:,:,3:],4,axis=2);pic[:,:,3]=255
            else:assert n.endswith('_BM'),n
            d=encode(d,pic)
        elif t==MRL:
            # Keep the donor material keys, only relocate resource paths.
            d=re.sub(rb'(?:player|weapon)\\[^\0]+',lambda m:m[0].replace(name.encode(),target.encode()),d)
        elif t not in (TEX,0x66c89ed2):continue
        result.append((n.replace(name,target),t,d))
    assert not mods,mods.keys()
    path=tpl.replace(name,target)
    fixed=[]
    for n,t,d in result:
        if t==MRL:
            data=bytearray(d)
            keys={f.u(d,f.u(d,24)+60*j+4):j for j in range(f.u(d,8))}
            for key in opaque[n]:
                q=f.u(d,24)+60*keys[key]
                assert f.u(d,q)==0x5fb0ebe4
                # GU templates using BM alpha as coverage must not
                # discard the source's opaque material by its specular map.
                data[q+31]&=254
            d=bytes(data)
        fixed.append((n,t,d))
    return NX+path,pack(fixed)
def equipment():
    used=set(getattr(Merge(),'namelist')())|set(json.loads(Path('sources/3.index.json').read_text()))
    for task in equip_paths():
        n,b=buildasset(*task)
        assert not any(p.endswith(n) for p in used)
        print(n,len(b),flush=True)
        yield n,b
if __name__=='__main__':
    for a in equipment():pass
