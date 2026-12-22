"""Read back V7 paths, collision ownership, HUD values and quest-start commands."""
from fields import *
from port import arc
from sim import *
import gusdl as gs,mod,sbc,hills,surface,markers,patrol8,extras,waypoint,lanes
from tower import TEX,MOD,MRL
from runtime import UNLOCK

def breakables(read):
    sh={(n,t):d for n,t,d in arc(read('arc/stage/m40d/m40d.arc'))}
    assert len([n for n,t in sh if t==gs.T_SDL])==4
    assert not any('stage/m18d/' in n for n,t in sh)
    room=next(mod.parse(d) for n,t,d in arc(read('arc/stage/m40d/a06.arc')) if t==MOD and n.endswith('/m05a06d'))
    assert not any(hills.group(n) for n in room['material_names'])
    for k,origin in hills.BASE.items():
        key=hills.key(k)
        sched=gs.parse(sh[f'stage/m05d/m05a06d/sdl/m05a06d-k{k:02}',gs.T_SDL])
        tracks={e['name']:gs.values(sched,e) for e in sched['ents'] if e['times'] is not None}
        assert tracks['mId']==[k] and tracks['mType']==[0] and tracks['mLevel']==[1]
        assert tracks['mBasePos'][0][:3]==origin and tracks['mAtType']==[1]
        assert tracks['mpModel'][0].replace(chr(92),'/')==key
        assert tracks['PartsDisp']==[1,1,0] and tracks['mOffset'][-1][1]<-500
        assert set(tracks['mKowareSeReqArea'])=={6}
        m=mod.parse(sh[key,MOD])
        assert m['meshes']==3 and all(hills.group(name)==k for name in m['material_names'])
        lib=sh[key,MRL]
        for off in range(*struct.unpack_from('<II',lib,20),76):
            texpath=lib[off+12:off+76].split(b'\0')[0].decode().replace(chr(92),'/')
            assert (texpath,TEX) in sh
        p=np.frombuffer(m['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
        expected=np.vstack([r[4] for r in __import__('scene').cafe_meshes(6) if hills.group(r[1])==k])
        assert np.allclose(p+origin,expected,atol=.001)
    rows=list(arc(read('loc/arc/stage/map_com/m40.arc')))
    kod=next(b for n,t,b in rows if t==hills.KOD)
    assert struct.unpack_from('<I',kod,4)[0]==4
    assert list(struct.iter_unpack('<4BH',kod[8:]))==[(6,i,i-1,0,100) for i in range(1,5)]
    hits=0
    for n,t,b in rows:
        if t!=sbc.T_SBC or 'a06d-a-' not in n or n.endswith('cam'):continue
        s=sbc.parse(b);wall='w00' in n
        tr,g,att=geom(6,wall)
        mask=att[g,3]>>8
        tri=np.frombuffer(s['tris'],'<u2').reshape(-1,16)
        v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
        for p in s['parts']:
            i=p['id'];_,_,j,k,o,r=p['pairs']
            ids=tri[j:j+k,6:9]
            assert ids.max()<r
            geom_i=v[o+ids];bit=0 if i==0 else 1<<((i-1)//2)
            assert np.array_equal(geom_i,tr[mask==bit])
            if not wall and i:
                for x,y,z in geom_i.mean(1):
                    assert len(vertical(tr[mask==0],x,z))>0
        for broken in range(16):
            visible={p['id'] for p in s['parts'] if p['id']==0 or not broken&(1<<(p['id']//2))}
            assert 0 in visible and len(visible)==5-broken.bit_count()
            hits+=1
    assert hits==64
    print('Four breakable controllers and all 12 model pieces matched. Checked 16 part combinations on 4 collision files and the permanent floor.')

def audit(z,v):
    read=lambda n:z.read(ROOT+NX+n)
    for lang in LANGS:
        key=lang+'/arc/stage/map_com/m40_'+lang+'.arc'
        markers.verify(v.read(ROOT+NX+key),read(key))
    print('11 full-map area coordinates and ring sizes in 7 languages. All other GUI fields unchanged.')
    for a in range(12):
        rows=list(arc(read(f'arc/stage/m40d/a{a:02}.arc')))
        f=gs.parse(next(b for n,t,b in rows if n.endswith('-f') and t==gs.T_SDL))
        fog=next(tr for _,name,_,tr in gs.objects(f) if name=='ColorFog')
        val=lambda k:gs.values(f,fog[k])[0]
        assert np.allclose(val('mColor')[:3],surface.weather(a)[0])
        assert val('mEnd')>val('mStart')>=1700 and .07<=val('mDensity')<.22
        for _,name,_,tr in gs.objects(f):
            if name=='HazeFilter':
                assert gs.values(f,tr['Draw'])==gs.values(f,tr['Move'])==[0]
                assert not np.any(gs.values(f,tr['mHazeSpeed']))
        if a==8:
            model=next(mod.parse(b) for n,t,b in rows if t==MOD and n.endswith('/m05a08d'))
            r=model['mesh_list'][0]
            assert model['material_names'][r['material']]=='XfB_W_SandUnderlay'
            vtx=np.frombuffer(model['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
            ix=np.frombuffer(model['ib'],'<u2',r['numIndices']+1,r['indexStart']*2).reshape(-1,4)
            t,g,attr=geom(8)
            assert np.allclose(vtx[ix[:,:3]]+[0.,105.,0.],t[(attr[g,2]&0x8000)==0],atol=.001)
            print(len(ix),'Area 10 floor triangles covered with a matching visual backing.')
    print('12 land fog colours verified against MH3U. Moving haze off.')
    paths=0;dist=[]
    for n,kind,b in arc(read('loc/arc/stage/map_com/m40.arc')):
        if kind==0x947f3c8:
            for o in extras.stage5(b):
                if o['mAreaNo']!=6:continue
                k=n.split('/')[-1],o['mIndex']
                if k not in patrol8.ROUTES:continue
                ps=[np.array(struct.unpack('<3f',e['mPointPos'].to_bytes(12,'little'))) for e in extras.arr(o,'mAreaDataArray')]
                assert len(ps)==len(patrol8.ROUTES[k])
                for p,q in zip(ps,ps[1:]+ps[:1]):
                    assert lanes.clear(6,p,q,55)
                    dist.append(patrol8.space(p,q))
                paths+=1
        if kind==0x5f36b659 and n.endswith('a06'):
            nodes=waypoint.parse(b)['nodes']
            dr=[patrol8.space(np.array(j['pos']),np.array(nodes[k]['pos'])) for j in nodes for k,*_ in j['links'] if k>j['id']]
            assert min(dr)>510
    assert paths==6 and min(dist)>650
    print('Idle patrols',paths,'legs',len(dist),'minimum clearance',int(min(dist)),'waypoint links',len(dr),'minimum clearance',int(min(dr)))
    s=Sim(z.read(ROOT+'exefs/subsdk1'))
    s.put(R,REC);s.put(G+0x188ca48,ACT);s.put(ACT+0x48,5)
    for q in [0,11399,*UNLOCK,11399,0]:
        s.put(MGR+0xe0,q)
        for a in range(12):
            s.put(REC+0x182,a);s.put(R+4,0);s.call(0x18964)
            assert s.get(R+4)==int((q in UNLOCK and a==6) or (q==11399 and a in (5,7)))
    print('Breakables start intact on all 16 Sandy Plains quests. Original Dunes startup commands preserved.')
if __name__=='__main__':
    audit(zipfile.ZipFile(sys.argv[1]),zipfile.ZipFile(sys.argv[2]))
