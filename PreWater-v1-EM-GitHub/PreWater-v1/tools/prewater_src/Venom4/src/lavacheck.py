"""Validate native lava and the exact scope of the V3 to V4 changes in both final ZIPs."""
from fields import *
from tower import TEX,MRL,MOD
from port import arc
import re,sys,lava,mod,gusdl as gs
def check(old,new):
    assert old.testzip() is new.testzip() is None
    extra=ROOT+NX+'arc/enemy/ems040_13.arc'
    room7=ROOT+NX+'arc/stage/m42d/a07.arc'
    assert set(old.namelist())|{extra}==set(new.namelist()) and len(new.namelist())==117
    changed=[x for x in old.namelist() if new.read(x)!=old.read(x)]
    assert set(changed)=={ROOT+'exefs/subsdk1',room7}
    print('Two changes and one addition. All quests, gathering, collision, spawns, transitions and map UI match V3.')
    def read(z,x):return {(n,t):d for n,t,d in arc(z.read(x))}
    bef=read(old,room7);aft=read(new,room7)
    assert set(bef)==set(aft)
    delta=[k for k in aft if bef[k]!=aft[k]]
    assert len(delta)==2 and {t for n,t in delta}=={MOD,gs.T_SDL}
    key=next(k for k in delta if k[1]==MOD)
    def modeldata(b):
        obj=mod.parse(b)
        return obj,np.frombuffer(obj['vb'],'u1').reshape(-1,24)
    prev,src=modeldata(bef[key]);now,dst=modeldata(aft[key])
    assert prev['ib']==now['ib'] and np.array_equal(src[:,:20],dst[:,:20]) and np.array_equal(src[:,23],dst[:,23])
    pick=[]
    for me in now['mesh_list']:
        if now['material_names'][me['material']].startswith('XfB_Coastal_') or me['alpha']:continue
        pick.extend(np.frombuffer(now['ib'],'<u2',me['numIndices']+1,me['indexStart']*2).reshape(-1,4)[:,:3].ravel())
    ix=np.unique(pick)
    x,y,z=src[ix,:12].copy().view('<f4').T
    ix=ix[(abs(y)<500)&(abs(x)<3750)&(z<1600)&(z>-6700)]
    assert len(ix)>2000 and max(dst[ix,20])<127
    oldc,newc=[v[ix,20:23].mean(0) for v in (src,dst)]
    assert oldc[0]<newc[0] and 1.15<newc[0]/newc[1]<1.33 and newc[1]>newc[2]
    print('Area 7 sample of',len(ix),'low terrain vertices. Mean RGB',oldc.round(1),'to',newc.round(1),'with no red channel clipping in the sample.')
    shared=read(new,ROOT+NX+'arc/stage/m42d/m42d.arc')
    key=('effect/pec/pec_m05d',0x6fcc7ad4)
    pec=next(d for _,t,d in arc((lava.GU/'m08d.arc').read_bytes()) if t==0x6fcc7ad4)
    for a in (7,9):
        o=12+8*a
        assert shared[key][o:o+8]==pec[o:o+8]
    print('Volcano particle colors verified in Areas 7 and 10.')
    camp=read(new,ROOT+NX+'arc/stage/m42d/a00.arc')
    assert all('molten' not in n for n,t in camp)
    assert all(b'XfB_Coastal_' not in b for (n,t),b in camp.items() if t==MOD)
    print('No GU lava surface left at base camp.')
    count=nt=hot=mesh=holes=area=0
    for a in range(COUNT):
        files=read(new,ROOT+NX+f'arc/stage/m42d/a{a:02}.arc')
        path=f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
        obj=mod.parse(files[path,MOD]);lib=files[path,MRL]
        _,_,nm,ntx,_,to,mo=struct.unpack_from('<4s6I',lib)
        vert=np.frombuffer(obj['vb'],'u1').reshape(-1,24)
        p=vert[:,:12].copy().view('<f4').astype(float)
        uv=vert[:,16:20].copy().view('<f2').astype(float)
        roles=[];bad=0
        for i,s in enumerate(obj['material_names']):
            if not s.startswith('XfB_Coastal_'):continue
            role=s.split('_')[-1];roles.append(role)
            w=struct.unpack_from('<15I',lib,mo+i*60)
            mw,mb,ma,mt=lava.donor(role)
            assert w[0]==mw[0] and w[2:13]==mw[2:13] and w[14]%16==0
            block=lib[w[13]:w[13]+w[2]];an=lib[w[14]:w[14]+w[12]]
            assert block[:88]+block[92:]==mb[:88]+mb[92:] and an==ma
            assert struct.unpack_from('<I',an,8)==struct.unpack_from('<I',an,68)
            j=struct.unpack_from('<I',block,88)[0]-1
            assert 0<=j<ntx
            tpath=lib[to+76*j+12:to+76*j+76].split(b'\0')[0].decode().replace(chr(92),'/')
            assert files[tpath,TEX]==mt
            count+=1
            for m in obj['mesh_list']:
                if m['material']!=i:continue
                assert m['alpha']=={'vein':4,'fall':5}.get(role,0)
                ids=np.frombuffer(obj['ib'],'<u2',m['numIndices']+1,m['indexStart']*2).reshape(-1,4)[:,:3]
                pts=p[ids];uvs=uv[ids]
                mag=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)
                scale=abs(np.linalg.det(uvs[:,1:]-uvs[:,:1]))
                bad+=int(((mag>10000)&(scale*8000**2<mag)).sum())
                mesh+=1;nt+=len(ids)
        holes+=bad
        assert bad==0
        if a in lava.LIGHTS:
            s=gs.parse(next(d for (n,t),d in files.items() if n.endswith('-f') and t==gs.T_SDL))
            lamps=[]
            for _,name,_,tr in gs.objects(s):
                def first(k):return gs.values(s,tr[k])[0]
                if name=='s2-PointLight':
                    assert first('Draw') and first('mColor')[0]>first('mColor')[1]>first('mColor')[2]
                    lamps.append(first('mPos')[:3])
                if name=='AmbientLight':assert first('mColor')[0]>first('mColor')[2]
                if name.startswith(('HazeFilter','BloomFilter')) and 'Draw' in tr:assert not first('Draw')
            assert len(lamps)==2 and np.allclose(lamps,[x[0] for x in lava.LIGHTS[a]])
            if a==7:
                lights=[tr for _,name,_,tr in gs.objects(s) if name=='s2-PointLight']
                for tr in lights:
                    assert all(.45<col[0]<.55 and .4<col[1]/col[0]<.5 for col in gs.values(s,tr['mColor']))
                    assert all(2500<x<2800 for x in gs.values(s,tr['mEnd']))
                assert np.linalg.norm(np.subtract(*lamps))>sum(gs.values(s,t['mEnd'])[0] for t in lights)
                print('Area 7 local light falloff volumes are separated.')
            hot+=1
        if roles:print('Area',DISPLAY[a],*roles,'- full GU parameters, motion loops, textures and UV test passed.')
    assert hot==7 and count>=14
    print(count,'native animated materials on',mesh,'meshes and',nt,'triangles.',holes,'large collapsed UVs.',2*hot,'warm point lights.')
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as old,zipfile.ZipFile(sys.argv[2]) as new:check(old,new)
