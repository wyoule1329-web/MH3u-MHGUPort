"""Validate the serialized quest data and final route graph, including GU point filters."""
import hunts, huntroutes as h, xfs, waypoint
from fields import *
from port import arc
from sim import Sim,MGR
from runtime import HUNTS

def checks(read,raw,wall):
    rows={n:b for n,t,b in arc(read('loc/arc/stage/map_com/m40.arc'))}
    sim=Sim(raw)
    act=next(d for n,t,d in arc(Path('scratch/gu/nativeNX/loc/arc/resident.arc').read_bytes()) if n=='enemy/area_act_tbl/enemy')
    assert len(act)==12+137*44
    def rpp(a):
        d=rows[f'stage/_point_pos/map05/m05a{a:02}']
        assert d[:4]==b'RPP\0' and len(d)==12+32*struct.unpack_from('<I',d,8)[0]
        return [struct.unpack_from('<3fIHHf4BI',d,o) for o in range(12,len(d),32)]
    def point(a,f,other=None):
        return any(r[3]&f and r[-1]&(1<<group) and (other is None or r[9]==other and r[5]==0) for r in rpp(a))
    minimum=1e9
    for a in set(h.links(1))|set(h.links(6)):
        for r in rpp(a):
            p=np.array(r[:3])
            assert abs(floor(a,p)-p[1])<.1
            minimum=min(minimum,wall(a,p))
        way=rows[f'stage/_way_point/map05/m05a{a:02}']
        w=waypoint.parse(way);assert waypoint.build(w)==way
        reach={0}
        for _ in w['nodes']:
            reach.update({v for i in reach for v,*_ in w['nodes'][i]['links']})
        assert len(reach)==len(w['nodes'])
        for node in w['nodes']:
            p=node['pos'];assert abs(floor(a,p)-p[1])<.1
    assert minimum>250,minimum
    print('GU movement points checked on floor. Minimum wall clearance',round(minimum))
    for q in HUNTS:
        m,source,target,actor,star,*_=hunts.SPEC[q]
        print(port.quest(lambda n:read(n[len(NX):]),q))
        quest=list(arc(read(f'loc/arc/quest/q{q:07}.arc')))
        rec=quest[-1][2]
        assert rec[18:24]==bytes([star,5,5,0,50,3])
        assert rec[31]==1 and struct.unpack_from('<HH',rec,32)==(target,1) and not any(rec[36:41])
        assert struct.unpack_from('<H',rec,100)[0]==actor and not any(rec[113:165]) and not any(rec[204:214])
        assert rec[214] in (1,122,214) and not any(rec[215:223])
        sim.put(MGR+0xe0,q)
        assert sim.call(0xdd18,actor)==target
        assert sim.call(0xdd18,0x1022)==0x1022
        supp=next(b for n,t,b in quest if '/supp/' in n)
        assert struct.unpack_from('<8H',supp,24)==(23,2)*4
        for n,t,b in quest:
            if 'rem_sp' in n:assert sum(b[27:27+4*b[9]:4])==100
            if n.endswith('a') and 'rem_sp' in n:
                assert struct.unpack_from('<H',b,24)[0]=={1:1174,6:1427,58:3064}[m]
            if t==0x242bb29a:assert struct.unpack_from('<I',b,32)[0]==len(b)-58
        _,count,_,start,_,*coords=struct.unpack('<fIIIf3f',quest[0][2])
        p=np.array(coords)
        assert count==1 and start==h.SPAWN[m][0] and abs(floor(start,p)-p[1])<.02
        assert wall(start,p)>600 and all(np.linalg.norm((p-pos)[::2])>r+200 for u,d,pos,r,*_ in paths(ELF.read_bytes()) if u==start)
        em=next(key for key,v in h.MONSTERS.items() if v==m)
        def res(k):return rows[f'enemy/{k}/{em}_m32']
        def stage5(k):return [o for o in xfs.walk(xfs.parse(res(k))) if o.get('mMapNo')==5]
        def array(o):
            v=o['mAreaSelDataArray']['mpArray']
            return v if isinstance(v,list) else [v]
        info=res('map_info')
        adj=h.links(m)
        assert struct.unpack_from('<4H',info,h.INFO)==(h.mask(adj),1<<h.EAT[m][0],1<<10,0)
        links={o['mKind']:array(o) for o in stage5('area_link')}
        choices={o['mAreaNo']:array(o) for o in stage5('area_select')}
        assert choices.keys()==adj.keys()
        idx={1:0,6:114,58:114}[m]
        *moves,group=act[44+44*idx:49+44*idx]
        assert moves==([0,1,0,1] if m==1 else [9]*4)
        assert point(h.EAT[m][0],128) and point(10,64)
        for a in adj:
            assert all(struct.unpack_from('<3H',info,h.INFO+8+6*a))
            for z in adj:
                dist=len(h.routes_from(m,a)[z])-1
                for k in (1,2):assert links[k][a][f'A{z:02}']==dist
            assert links[4][a]['A10']==len(h.routes_from(m,a)[10])-1
            for z in adj[a]:
                if m==1:assert point(a,4) and point(z,16)
                else:assert point(a,2,z) and point(z,32) and point(z,1,a)
            actual={}
            for case in choices[a]:
                back=case['BackArea'] if case['Status'] else None
                actual[back]=[(case[f'Next{i}Rand'],case[f'Next{i}Area']) for i in range(1,5) if case[f'Next{i}Area']!=255]
            assert actual==h.transitions(m)[a]
        print('Spawn in',DISPLAY[start],'· GU move types',moves,'· MH3U choices',sum(map(len,choices.values())),'· stay areas',sorted(DISPLAY[a] for a in adj))
