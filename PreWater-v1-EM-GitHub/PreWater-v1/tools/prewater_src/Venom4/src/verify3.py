"""Check the delta against the tested V2 and exercise the target HUD handler."""
from validate2 import *
from catalogue import threeitems
from workshop import ITEMS
from ludroth import crc,one
import posecheck

def hud(raw):
    x=s.Sim(raw)
    x.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    x.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    assert x.get(s.M+0x1bce9c+4*177)==228 and x.get(s.M+0x1bce9c+4*39)==39
    assert x.get(s.M+0x7ba4)==int.from_bytes(asm(0x7ba4,'bl 0x180200'),'little')
    # Emulate one valid GU UI, a sprite and a texture entry. Stub only the
    # GU lookup and resource service. The actual sprite copy code runs.
    ui,gui,objs,obj,kinds,spr,tab,entry,ids,atlas=range(s.A+0x50000,s.A+0x5a000,0x1000)
    for addr,value in [(s.R,ui),(s.R+4,0),(s.R+8,0),(s.R+72,ids),(ui+0x24,gui),
                   (gui+0x298,1),(gui+0xf8,objs),(objs,obj),(obj+0xd8,kinds),
                   (kinds,spr),(spr+0x78,tab),(entry+0x28,tab)]:
        x.put(addr,value)
    def stub(addr,v):
        x.stub(addr,f'movw r0,#{v&65535}\nmovt r0,#{v>>16}')
    stub(s.G+0xb80fd0,entry)
    stub(s.M+0x1c33c,atlas)
    count=0
    for q in [0,11156,HUNT,PEAK,11201,11278]:
        x.put(s.MGR+0xe0,q)
        for pair in [(2,7),(2,5),(3,7)]:
            x.put(ids,pair[0]);x.put(ids+4,pair[1])
            for idx in [0,39,40,228,234,235,244]:
                x.put(s.R+12,idx);x.put(spr+0x104,0)
                want={(HUNT,228):234,(PEAK,39):235}.get((q,idx),idx) if pair==(2,7) else idx
                assert x.call(0x180200)==0
                assert x.get(s.R+12)==want,(q,pair,idx,want,x.get(s.R+12))
                if want>=196:
                    assert x.get(spr+0x100)>>16==0x4d48
                    assert x.get(x.get(spr+0x104)+0x28)==atlas
                else:assert x.get(spr+0x104)==0
                count+=1
    x.put(ids,2);x.put(ids+4,7)
    x.put(s.MGR+0xe0,11156)
    x.put(s.G+0x188ad90+0xa8,s.A+0x62000)
    for q,icon,want in [(HUNT,228,234),(PEAK,39,235)]:
        x.put(s.A+0x62000+0xd68,q);x.put(s.R+12,icon)
        x.call(0x180200)
        assert x.get(s.R+12)==want
    print(count,'HUD cases and both live quest ID overrides passed. Sprite copy and atlas assignment checked with stub textures.')

def items(old,new):
    def table(data):
        class Overlay(Merge):
            def read(self,n):
                return data if n==ROOT+f.TUNDRA else get(n[len(ROOT):])
        return f.Data(Overlay(),gu,CAFE).existing('itemData')
    a=table(old);b=table(new)
    assert a[:-12]==b[:-12]
    cf=ELF.read_bytes()
    titles=threeitems()
    for i,key in enumerate(ITEMS):
        start=0xeef4d8+20*key
        shape,colour=cf[start+4:start+6]
        x,y=a[-12+i],b[-12+i]
        assert x[:16]+x[18:]==y[:16]+y[18:]
        assert y[17]==colour==(7 if i<6 else 5)
        assert y[16]=={24:12,32:10,15:11,10:13,11:14}[shape]
        print(S+i,titles[key],['orange','purple'][i//6],'shape',y[16])

def suits(z):
    total=cuts=verts=0
    for src,tpl,num,q in equip.equip_paths():
        if q not in (543,544):continue
        rows=list(arc(z.read(ROOT+NX+tpl.replace('533',str(q)))))
        textures={n:b for n,t,b in rows if t==TEX}
        m=mod.parse(one(rows,MOD))
        material=one(rows,MRL)
        orig=list(cafe_arc(CAFE/src))
        source=mod.parse(equip.le(one(orig,MOD)))
        visible=[x for x in m['mesh_list']if x['stride']==28]
        assert [(x['group'],x['material'],x['numVertices'])for x in visible]==[(x['group'],x['material'],x['numVertices'])for x in source['mesh_list']]
        refs=[f.cstr(material,40+76*j).replace('\\','/')for j in range(f.u(material,12))]
        assert set(refs)==set(textures)
        def img(i):return np.asarray(tex.decode(textures[refs[i-1]]))
        assert len(source['material_names'])==len(m['material_names'])==f.u(material,8)
        matched=set()
        for j in range(f.u(material,8)):
            w=struct.unpack_from('<15I',material,f.u(material,24)+60*j)
            key,=[k for k in m['material_names'] if crc(k)==w[1]]
            matched.add(key)
            assert w[13]+w[2]<=len(material)
            mask=key.startswith('XfBA')
            assert mask==bool(w[7]&0x1000000)
            descriptors=list(struct.iter_unpack('<III',material[w[13]:w[13]+12*(w[6]&4095)]))
            assert [v for a,v,t in descriptors if v in (0x171dd572,0x8e54a573)]==[0x8e54a573 if mask else 0x171dd572]
            slots={a:v for a,v,t in descriptors if a&15==3}
            assert all(0<i<=len(refs)for i in slots.values())
            base=slots[0x371dcdc3]
            assert ('_skin_' in key)==('_skin_' in refs[base-1])
            if mask:assert '_cut_' in refs[base-1] and img(base)[:,:,3].min()==0
            elif '_skin_' not in key:assert img(base)[:,:,3].min()==255
            assert ('_env' in key)==(0x382dcdc3 in slots)
            if '_env' in key:
                assert refs[slots[0x385dcdc3]-1].endswith('_BM+A')
                assert '_env_p' in refs[slots[0x382dcdc3]-1]
            cuts+=mask;total+=1
        assert len(matched)==len(m['material_names'])
        for x in visible:
            v=np.frombuffer(m['vb'],'u1',x['numVertices']*28,x['streamOff']+28*x['vertexStart']).reshape(-1,28)
            tags=np.array([k['index']for k in m['bone_list']])[v[:,16:20]]
            assert tags.max()<20
            verts+=len(v)
    print('20 Ludroth Z files,',verts,'skinned vertices,',total,'independent materials,',cuts,'intentional cutouts. All main albedos opaque. No cloth-only joint references.')

if __name__=='__main__':
    with zipfile.ZipFile('VenomHuntsV2.zip')as old,zipfile.ZipFile(PACK)as z:
        hud(z.read(ROOT+f.SUB))
        items(old.read(ROOT+f.TUNDRA),z.read(ROOT+f.TUNDRA))
        suits(z)
    posecheck.data()
    print('Verified',sha256(PACK.read_bytes()).hexdigest())
