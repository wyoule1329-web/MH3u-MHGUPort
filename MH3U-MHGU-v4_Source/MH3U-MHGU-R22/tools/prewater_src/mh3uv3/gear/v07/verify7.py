"""Independent readback of v7, using MH3U tables, GU resident data and v6 inputs."""
from gear import *
from poses import validate
import json
from scipy.spatial import cKDTree

def resources(rr,key):
    data={(k,t):d for k,t,d in rr}
    assert len(data)==len(rr)
    m=tm.parse(data[key,M])
    mat=data[key,L]
    n,nt,_,tp,mp=u('<5I',mat,8)
    refs=[mat[tp+76*i+12:tp+76*i+76].split(b'\0')[0].decode()for i in range(nt)]
    assert set(refs)==set(k for k,t,d in rr if t==T)
    for k in refs:
        v=data[k,T]
        assert tex.reencode_gu_container(v)==v
        assert tex.decode(v).size
    bindings={w[1]:(w,z)for w,b,z in pmrl([(key,L,mat)])}
    assert len(bindings)==n
    assert {crc(name)for name in m['material_names']}==set(bindings)
    for w,z in bindings.values():
        for a,b,c in z:
            if a&15==3:assert 1<=b<=nt
    draws=0
    for q in m['mesh_list']:
        if q['stride']!=28 or q['group']==100:continue
        assert q['visible'] and q['drawMode']&1 and q['lod']
        assert q['material']<len(m['material_names'])
        tri=np.array(model.strip_triangles(m['ib'],q['indexStart'],q['numIndices']))
        assert len(tri) and tri.min()>=q['vertexStart'] and tri.max()<q['vertexStart']+q['numVertices']
        draws+=len(tri)
    assert draws
    return m,bindings,refs,draws

def test_weapons(z,res,db,strings):
    base=reg('glacial_agnaktor')
    assert sha(base)=='190cef86e740186ff16f053b79d2ba53fe8cd1caf2375b169c29d910248efc31'
    named=[d for k,i,d in rows(base,['weapon11MsgData'])if type(d)==str and i%6==0]
    assert named==['Dichotomy','Elemenders']==strings['WSword'][45:47]
    assert all(db[0x57069+28*i]==36 for i in (45,46))
    assert [(i,u('<H',d,4)[0])for k,i,d in rows(base,['weapon11BaseData'])]==[(163,32),(164,32)]
    desc=next(d for k,t,d in res if k.endswith('pl_w11'))
    assert u('<I',desc,4)[0]>32 and desc[8+16*32:24+16*32]==desc[8+16*13:24+16*13]
    before=file(wp(32))
    after=z.read(root+wp(32))
    assert len(before)==len(after) and before[12+80*6:]==after[12+80*6:]
    rawrows=read(after)[1]
    assert [(k.replace('013','032'),t,d)for k,t,d in read(before)[1]]==rawrows
    ref=wii.cafe('arc/weapon/mod/w11/w11_36.arc')
    for hand in 'lr':
        key=f'weapon\\w11\\sou032\\sou_{hand}032'
        m,bindings,refs,draws=resources(rawrows,key)
        d=next(d for k,t,d in ref if k.endswith('sou_'+hand+'036') and t==M)
        orig=tm.parse(regear.conv(d,True))
        assert sum(q['numVertices'] for q in m['mesh_list'] if q['stride']==28)==416
        v=np.frombuffer(orig['vb'],'u1').reshape(-1,28)
        assert len(v)==416
        pos=v[:,:12].copy().view('<f4')
        uv=v[:,16:24].copy().view('<f4')
        uv[:,1]=1-uv[:,1]
        s=np.frombuffer(m['vb'],'u1',len(v)*28).reshape(-1,28)
        pos2=s[:,:6].copy().view('<i2')/32767
        uv2=s[:,20:24].copy().view('<f2')
        a,b=np.c_[pos,uv],np.c_[pos2,uv2]
        delta=max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max())
        assert delta<.00025
        print('PASS',key,'links to its own material and textures.',draws,'visible triangles. All 416 source positions and UVs matched.')
    print('PASS Dichotomy / Elemenders reference pair 032. All compressed resources unchanged.')

def test_armor(z,db,strings):
    solid=cutouts=draws=0
    old=reg('tundra')
    data=z.read(root+TUNDRA)
    assert len(data)==len(old) and sum(x!=y for x,y in zip(data,old))==2
    msg={i:d for k,i,d in rows(data,['armorSeriesData'])if type(d)==str}
    ids={i:u('<H',d,11)[0] for k,i,d in rows(data,['armorSeriesData']) if type(d)==bytes}
    assert (ids[1398],ids[1399])==(569,570)
    for j in (0,1):
        for part,(kind,(f,i,_)) in enumerate(zip([4,0,1,2,3],art)):
            pos=u('>I',db,0xf05be8-0xde4360-0x10a000+4*kind)[0]-0x1010a000
            assert db[pos+24*(i+j)+2:pos+24*(i+j)+4]==bytes([143+j])*2
            assert msg[(1398+j)*10+part]==strings[f][i+j]
        print('PASS',msg[(1398+j)*10].split()[0],'/ MH3U',143+j,'/ GU series',1398+j,'/ model',ids[1398+j])
    assert {n[-2:] for n,i,count,rec,d in tables(data) if 'armorCreateA' in n and d[:4]==pack('<HH',1398,1399)}=={'00','01','02','03','04'}
    print('PASS Exactly two bytes changed in tundra.bin. All five recipe pairs, stats, skills, messages and unrelated rows unchanged.')
    for g,a,b,p in families():
        rr=read(z.read(root+armor(g,b,p)))[1]
        m,mats,paths,count=resources(rr,stem(g,b,p))
        draws+=count
        source=raw(g,a,p)
        textures={k:d for k,t,d in rr if t==T}
        original=next(d for k,t,d in source if t==T and k==stem(g,a,p)+'_BM')
        assert np.array_equal(tex.decode(gx.gu(original)),tex.decode(textures[stem(g,b,p)+'_BM']))
        for key,old,albedo,env in mh3mats(source):
            w,params=mats[crc(key.replace(str(a),str(b)))]
            slots={x>>20:paths[y-1] for x,y,_ in params if x&15==3}
            cut=bool(old[7]&8)
            assert bool(w[7]&0x1000000)==cut
            assert params[13][1]==(0x8e54a573 if cut else 0x171dd572)
            if cut:
                cutouts+=1
                assert (w[7]>>8&255)==(old[7]>>16&255)
            else:solid+=1
            if '_skin_' not in key:assert params[8][1]==(0xa826a57e if cut else 0x9e8c857f)
            assert slots[0x371]==albedo.replace(str(a),str(b))
            assert bool(env)==(0x382 in slots)
            if env:
                assert slots[0x382].endswith('_env_p016_BM') and slots[0x385].endswith('_BM+A')
            assert (w[6]>>21&255)==(2 if '_skin_' in key else 3 if '_sym_' in key else 0)
    print('PASS',draws,'visible armor triangles.',solid,'solid materials and',cutouts,'source cutouts. All albedo, skin, specular and reflection links resolved. Full-resolution color maps match MH3U.')
    validate(z)

def slots(res):
    ar=next(d for k,t,d in res if k.endswith('armorSeriesData'))
    native={j:u('<H',ar,19+127*j)[0]for j in range(u('<I',ar,4)[0])}
    assert native[869]==533 and native[870]==534
    assert not set(native.values()) & {569,570}
    assert 32 not in [u('<H',d,12+j*34)[0] for k,t,d in res if k.endswith('weapon11BaseData') for j in range(u('<I',d,4)[0])]
    owners=set()
    for z in [R,V,B]:
        for k in z.namelist():
            if 'arc/player/com/' in k:assert '/569/' not in k and '/570/' not in k
            if 'mhgu_de/' in k and k.endswith('.bin') and z.open(k).read(4)==b'MH4P':
                for n,j,d in rows(z.read(k),['armorSeriesData','weapon11BaseData']):
                    if type(d)!=bytes:continue
                    if n.endswith('armorSeriesData'):assert u('<H',d,11)[0] not in (569,570)
                    elif u('<H',d,4)[0]==32:owners.add((k.split('/')[-1],j))
    assert owners=={('glacial_agnaktor.bin',163),('glacial_agnaktor.bin',164)}
    print('PASS Checked',len(native),'native armor records and mod inputs. New model slots are free. Original Nargacuga slots 533 and 534 untouched.')

def run():
    expected={root+k for k in ORIGINALS}|{root+armor(g,b,p)for g,a,b,p in families()}
    manifest=json.loads((OUT/'manifest.json').read_text())
    with ZipFile(OUT/PATCH) as z:
        assert set(z.namelist())==expected==set(manifest) and len(z.namelist())==22 and z.testzip() is None
        assert all(sha(z.read(k))==v['after'] for k,v in manifest.items())
        for k,h in ORIGINALS.items():assert sha(file(k))==h
        print('PASS ZIP integrity and hashes. Exactly 22 romfs files. No executable, quest, enemy or Gigginox armor files.')
        res=read(src(R,'loc/arc/resident.arc'))[1]
        slots(res)
        db=rodata()
        text=strings()
        test_weapons(z,res,db,text)
        test_armor(z,db,text)
    print('Offline checks only. Suyu smithy and hunt rendering have not been tested.')
if __name__=='__main__':run()
