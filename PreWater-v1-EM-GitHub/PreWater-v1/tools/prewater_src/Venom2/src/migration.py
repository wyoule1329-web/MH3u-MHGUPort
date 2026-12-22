"""Walk the final serialized route tables and exercise the actual patched ARM routines."""
from sim import *
from unicorn.arm_const import UC_ARM_REG_FPEXC, UC_ARM_REG_C1_C0_2, UC_ARM_REG_R4
import volcanic as h, volcanic as ex, navigation
import lanes,waypoint
class ho:
    FOLLOW=0x17b800
    INIT=0x17b300
    GATES=[(0x2be8,0x468d8,0x17b400,2,False),(0x2c50,0x44f94,0x17b500,2,True),
           (0x2cb8,0x4503c,0x17b600,4,False),(0x2d20,0x450ec,0x17b700,9,False)]
from fields import NX, DISPLAY, np
from port import arc
from collections import Counter

def candidates(rows,a,z):
    # GU's area_link search. A bad signed distance can abort the entire move.
    def distance(a,z):
        n=rows[a][f'A{z:02}'] if z else 255
        return n if n<128 else n-256
    if distance(a,z)==1:return {z}
    options={}
    for i in range(13):
        if i==a:continue
        if distance(a,i)==0:return {z}
        if distance(a,i)==1:
            assert distance(i,z)>=0,(a,i,z)
            options[i]=distance(i,z)
    assert options and min(options.values())<100,(a,z)
    return {i for i,v in options.items() if v==min(options.values())}

def test(full,base):
    new=zipfile.ZipFile(full);src=zipfile.ZipFile(base)
    raw=new.read(ROOT+'exefs/subsdk1')
    read=lambda k:new.read(ROOT+NX+k)
    old=lambda k:src.read(ROOT+NX+k)
    r={n:b for n,t,b in arc(read('loc/arc/stage/map_com/m42.arc'))}
    tot=Counter()
    clock=h.timers(old)
    stops={}
    for a in range(1,10):
        pp=lanes.records(r[f'stage/_point_pos/map05/m05a{a:02}'])
        way=waypoint.parse(r[f'stage/_way_point/map05/m05a{a:02}'])
        ns=way['nodes']
        for i,n in enumerate(ns):
            for j,*_ in n['links']:
                if j<=i:continue
                assert navigation.visible(a,np.array(n['pos']),np.array(ns[j]['pos'])),(a,i,j)
                tot['waypoint links']+=1
        for z in {u[8] for u in pp if u[3]&2}:
            rows={(u[3]&3,u[5]):u for u in pp if u[8]==z}
            assert len(rows)==4
            edge,far=rows[2,0],rows[2,2]
            assert edge[:3]==rows[1,2][:3] and far[:3]==rows[1,0][:3]
            assert (edge[7]-rows[1,0][7])%360==180
            p,v=np.array(edge[:3]),np.array(far[:3])
            assert lanes.dist(p,v)>300 and lanes.clear(a,p,v,50),(a,z,p,v)
            assert any(lanes.dist(p,np.array(n['pos']))<351 and lanes.clear(a,p,np.array(n['pos']),60) for n in ns)
            stops[a,z]=p
    print('Distinct approaches',len(stops))
    s=Sim(raw)
    u=s.u
    u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    # The game-side transfer routines are outside this supplied module. Stop
    # at each branch and report which game destination was reached.
    for j,addr in enumerate((0x8f73c,0x8f71c,0x90854,0x91e80)):s.stub(G+addr,f'mov r0,#{71+j}')
    for addr in (0x19578,0x411d4,*(g[1] for g in ho.GATES)):s.stub(M+addr,'mov r0,#0')
    en=A+0x50000
    s.put(en+0x1428,REC);s.put(R+16,en)
    def wr(x,v):u.mem_write(en+x,bytes([v]))
    def f(x,v):u.mem_write(en+x,struct.pack('<f',v))
    def pos(p):u.mem_write(REC+0x40,struct.pack('<3f',*p))
    def follow():
        s.put(R,en)
        return s.call(ho.FOLLOW)
    def move(q,tid,a,z,kind,edge):
        s.put(MGR+0xe0,q);s.put(en+0xb5f0,tid);wr(0xb5f7,0)
        wr(0x1053,5);wr(0x1054,a);wr(0x73f8,z);wr(0x73f7,255)
        wr(0x73f0,1);wr(0x7420,1)
        wr(0x73f5,2);wr(0x73f6,z);wr(0x73f9,z)
        f(28,1)
        u.mem_write(en+0xba4e,struct.pack('<HBB',kind,0,1))
        s.put(en+0xba44,0x24)
        u.mem_write(en+0xb9e0,struct.pack('<3f',*edge));pos(edge)
        s.put(R,kind);assert s.call(ho.INIT)==0
    for q,m in h.QIDS.items():
        tid,actor=h.IDENT[m];donor=h.H[m][0]
        adj=h.links(m)
        def lookup(kind):return r[h.routepath(m,kind)]
        links={o['mKind']:ex.arr(o) for o in ex.stage5(lookup('area_link'))}
        choices={o['mAreaNo']:ex.arr(o) for o in ex.stage5(lookup('area_select'))}
        spawn=struct.unpack_from('<I',list(arc(read(f'loc/arc/quest/q{q:07}.arc')))[0][2],12)[0]
        assert spawn in adj
        assert choices.keys()==adj.keys()
        for area,options in choices.items():
            original=h.transitions(m)[area]
            assert len(options)==len(original)
            for e in options:
                back={0:None,2:e['BackArea'],4:255}[e['Status']]
                got=[(e[f'Next{i}Rand'],e[f'Next{i}Area']) for i in range(1,5) if e[f'Next{i}Area']!=255]
                assert got==original[back] and sum(k for k,v in got)==100
                tot['MH3U branches']+=1
        for o in ex.stage5(lookup('area_patrol')):
            a=o['mAreaNo'];ps=h.patrol(m,a)
            for e,pt in zip(ex.arr(o,'mAreaDataArray'),ps,strict=True):
                p=np.array(struct.unpack('<3f',e['mPointPos'].to_bytes(12,'little')))
                assert np.allclose(p,pt) and navigation.sample(a,*p) is not None
                ns=waypoint.parse(r[f'stage/_way_point/map05/m05a{a:02}'])['nodes']
                assert any(lanes.dist(p,np.array(n['pos']))<71 for n in ns)
                tot['patrol points']+=1
        local=0
        for a,near in adj.items():
            timers=struct.unpack_from('<3H',lookup('map_info'),h.INFO+8+6*a)
            schedule=clock[h.FAM[m]]
            assert min(timers)>0 and timers==schedule[sorted(adj).index(a)%len(schedule)],(q,a,timers)
            tot['timer values']+=3
            for mask,goals in ((1,[e[f'Next{i}Area'] for e in choices[a] for i in range(1,5) if e[f'Next{i}Area']!=255]),(2,[h.H[m][3]]),(4,[h.H[m][4]])):
                rows=next(v for k,v in links.items() if mask&k)
                for goal in goals:
                    def visit(b,path):
                        if b==goal:return
                        assert b not in path and len(path)<11
                        for nxt in candidates(rows,b,goal):
                            assert nxt in adj[b] and (b,nxt) in stops and (nxt,b) in stops
                            visit(nxt,path+[b])
                    visit(a,[])
                    tot[{1:'normal options',2:'feeding paths',4:'rest paths'}[mask]]+=1
            for z in near:
                edge=stops[a,z]
                local+=1
                for kind in (1,2,3,5,9):
                    move(q,tid,a,z,kind,edge)
                    pos(edge+[475,0,0])
                    assert s.call(0x2754,en)==1
                    assert s.get(en+0xba44)==4 and u.mem_read(en+0x1054,1)[0]==a
                    tot['edge checks']+=1
                for j,(site,handler,wrapper,kind,arrival) in enumerate(ho.GATES):
                    move(q,tid,a,z,kind,edge)
                    if arrival:wr(0x1054,z);wr(0x73f7,a)
                    u.reg_write(UC_ARM_REG_R4,en)
                    assert s.call(site-12)==71+j,(q,a,z,kind)
                    tot['GU branch checks']+=1
                # Exercise 300 active frames of circling for every directed hop.
                move(q,tid,a,z,2,edge)
                pos(edge+[800,0,0]);assert not follow()
                for frame in range(300):
                    pos(edge+([860,0,0] if frame%2 else [0,0,800]))
                    assert follow()==int(frame==299),(q,a,z,frame)
                assert s.get(R)==1 and s.get(en+0xba44)==4
                tot['near stalls']+=1
                # Repeat every directed exit with the long timeout. Verify
                # that a hold, a pause and an inactive actor cannot end it.
                move(q,tid,a,z,9,edge);pos(edge+[2500,0,0]);assert not follow()
                for frame in range(599):assert not follow(),(q,a,z,frame)
                f(28,0);assert not follow()
                f(28,1);wr(0x7420,0);assert not follow()
                wr(0x7420,1);s.put(en+0xba44,0x124);assert not follow()
                s.put(en+0xba44,0x24);assert follow()==1
                tot['far stalls']+=1
                move(q,tid,a,z,2,edge);pos(edge+[950,0,0]);assert not follow()
                f(28,299.5);assert not follow()
                pos(edge+[780,0,0]);f(28,1);assert not follow()
                f(28,299.5);assert not follow()
                f(28,.5);assert follow()==1
                tot['progress resets']+=1
        print(q,h.H[m][1],              'start',DISPLAY[spawn],'directed cases',local,flush=True)
        # Distant stall takes twice as long. Progress resets the clock. A
        # paused frame, a hold and an off-owner tick may not advance it.
        move(q,tid,a,z,9,edge);pos(edge+[2500,0,0]);assert not follow()
        f(28,299);assert not follow()
        pos(edge+[2300,0,0]);assert not follow()
        f(28,1)
        for _ in range(599):assert not follow()
        f(28,0);assert not follow()
        f(28,1);wr(0x7420,0);assert not follow()
        wr(0x7420,1);s.put(en+0xba44,0x124);assert not follow()
        s.put(en+0xba44,0x24);assert follow()==1
        for off,bad in [(0x1053,6),(0x1054,0),(0x73f0,0),(0x73f8,255),(0xba50,1),(0xba51,0),(0x7420,0),(0xb5f7,1)]:
            move(q,tid,a,z,2,edge);wr(off,bad);assert not follow()
        for other in [11199,11399,0,donor,11293]:
            move(other,tid,a,z,2,edge)
            assert not follow() and not s.call(ho.GATES[0][2])
        move(q,0x1234,a,z,2,edge);assert not follow()
        move(q,tid,a,z,2,edge);pos(edge+[0,350,0]);assert not follow()
        move(q,tid,a,z,0,edge);assert not follow()
        move(q,tid,a,z,2,edge);pos(edge+[800,0,0]);assert not follow()
        f(28,299);assert not follow()
        move(q,tid,a,z,2,edge);pos(edge+[800,0,0]);assert not follow()
        assert not follow()
    print('Route and ARM tests passed',dict(tot))
if __name__=='__main__':
    import sys
    test(*sys.argv[1:])
