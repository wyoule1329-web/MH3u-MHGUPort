"""Validate native lava and the exact scope of the V1 -> V2 changes in both final ZIPs."""
from fields import *
from tower import TEX,MRL,MOD
from port import arc
import re,sys,lava,mod,gusdl as gs
def check(old,new):
    assert old.testzip() is new.testzip() is None
    assert set(old.namelist())==set(new.namelist()) and len(new.namelist())==116
    common=ROOT+NX+'loc/arc/stage/map_com/m42.arc'
    changed=[x for x in new.namelist() if new.read(x)!=old.read(x)]
    for x in changed:
        assert (x==common or re.fullmatch(r'arc/stage/m42d/a(0\d|10)\.arc',x.removeprefix(ROOT+NX))
                or re.fullmatch(r'(\w+)/arc/stage/mapUI/m42d/a10_ui_\1\.arc',x.removeprefix(ROOT+NX))),x
    print(len(changed),'changed files. Executable, tour, rewards, spawns, gathering and other maps preserved.')
    def read(z,x):return {(n,t):d for n,t,d in arc(z.read(x))}
    bef=read(old,common);aft=read(new,common)
    assert set(bef)==set(aft)
    ids=[k for k in aft if bef[k]!=aft[k]]
    assert len(ids)==1 and ids[0][0].endswith('m05a10d-info') and ids[0][1]==0x65375d5
    src=bef[ids[0]];dest=aft[ids[0]]
    assert src[105]==dest[105]==9 and src[:92]==dest[:92] and src[96:100]==dest[96:100] and src[104:]==dest[104:]
    delta=np.array(struct.unpack_from('<3f',dest,92))-struct.unpack_from('<3f',src,92)
    assert tuple(delta)==(-86.,0.,-99.)
    print('Only the 9 -> 10 departure X and Z coordinates changed inside the common archive.',np.linalg.norm(delta).round(2),'game units')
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
            hot+=1
        if roles:print('Area',DISPLAY[a],*roles,'- full GU parameters, motion loops, textures and UV test passed.')
    assert hot==7 and count>=14
    print(count,'native animated materials on',mesh,'meshes and',nt,'triangles.',holes,'large collapsed UVs.',2*hot,'warm point lights.')
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as old,zipfile.ZipFile(sys.argv[2]) as new:check(old,new)
