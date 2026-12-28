"""v11 tests of the released ARM, live model slots, hitzones and Giggi geometry."""
from harness11 import Game,ROOT,RAM,A,MATS,Q,REC,MAIN,layout
from unicorn import UC_HOOK_MEM_WRITE
from regress11 import exercise
from giant11 import *
from skin11 import *
from review import world
import numpy as np
from gg5 import vertices,points
CHANGE=(0,1,4)
DATA=0x178f40

TUNE=RAM+0x4a000
BASE=TUNE+0x400
ALT=TUNE+0x500
PTR=REC+0x418

class Fight(Game):
    def __init__(self,module,table,values):
        super().__init__(module,table)
        self.calm,self.dark,self.alternate=values
        self.w(A+0x75ec,TUNE)
        self.w(TUNE+0x70,BASE)
        self.w(TUNE+0x74,ALT)
        self.cpu.mem_write(BASE,b''.join(self.calm))
        self.cpu.mem_write(ALT,b''.join(self.alternate))
        self.base_rows()
        self.writes=[]
        def written(c,access,address,size,value,user):
            self.writes.append((address,size))
        self.cpu.hook_add(UC_HOOK_MEM_WRITE,written,begin=REC,end=REC+0x1fff)
    def base_rows(self,at=BASE):
        for i in range(8):self.w(PTR+i*4,at+10*i)
    def pointers(self):
        return [self.u(PTR+i*4) for i in range(8)]
    def seen(self):
        return [bytes(self.cpu.mem_read(p,10)) if p else None for p in self.pointers()]
    def frame(self,*args,**kwargs):
        self.writes.clear()
        out=super().frame(*args,**kwargs)
        assert set(self.writes)<={(PTR+i*4,4) for i in CHANGE}
        assert len(self.writes)==len(set(self.writes))
        assert bytes(self.cpu.mem_read(BASE,80))==b''.join(self.calm)
        assert bytes(self.cpu.mem_read(ALT,80))==b''.join(self.alternate)
        return out
    def confirm(self,dark,restore=True):
        assert self.u(MATS+4)==self.objects[0 if dark else 1]
        assert self.u(A+0x110)&0x10001==1
        obj=[self.u(MATS+4*i) for i in range(6)]
        assert obj[2:5]==self.objects[2:5]
        assert all(self.u(x+8)==obj.count(x) for x in self.objects)
        assert set(obj)&set(self.objects[:2])==set(self.objects[:2])
        assert self.seen()==(self.dark if dark else self.calm)
        for i,p in enumerate(self.pointers()):
            if i not in CHANGE or (not dark and restore): assert p==BASE+10*i
            elif dark: assert p==ROOT+DATA+24*CHANGE.index(i)+12

def zones(mod,rows):
    d=next(x for k,t,x in rows if k.endswith('_dttune') and x[:3]==b'DTT')
    calm=[d[140+10*i:150+10*i]for i in range(8)]
    other=[d[220+10*i:230+10*i]for i in range(8)]
    angry=calm.copy()
    for j,i in enumerate(CHANGE):
        pos=256+0x178f40+j*24
        assert mod[pos+2:pos+12]==calm[i]
        angry[i]=mod[pos+12:pos+22]
        assert angry[i][3:]==calm[i][3:]
    return calm,angry,other

def check_runtime(old,new,boss):
    assert len(old)==len(new) and patch11(old)==new
    assert all(160<=i<192 or 256+START<=i<256+END or
               256+BACKUP<=i<256+BACKUP+len(alternate())
               for i,(a,b)in enumerate(zip(old,new)) if a!=b)
    table=layout(boss)
    rows=read(boss)[1]
    vals=zones(new,rows)
    assert vals==zones(old,rows)
    g=Fight(new,table,vals)
    v10=Fight(old,table,vals)
    # A tag mismatch and a host reset of group 0 reproduce a possible
    # cause of the report. This is a controlled test, not a Suyu trace.
    for x in [v10,g]:
        x.w(x.objects[1]+0x18,0)
        x.frame(True,1)
        x.w(A+0x110,(x.u(A+0x110)&~0x10001)|1)
        assert x.seen()==vals[1]
    assert v10.u(MATS+4)==v10.objects[1]
    g.confirm(True)
    assert g.u(MATS)==g.u(MATS+4)==g.objects[0]
    g.frame(False,0);g.confirm(False)
    print('PASS Simulated missing material tag and host visibility reset. v10 kept the pale body with hard hitzones. v11 selected dark and then restored normal.')
    count=0
    for actor in [3,3075]:
        for (q,post) in [(Q,0),(0,Q),(11159,Q)]:
            for order in [(True,),(False,),(False,True)]:
                for flags in [(1,3),(0,0),(0,3),(1,0)]:
                    g.load()
                    for x,tag in zip(g.objects,flags):g.w(x+0x18,tag<<22)
                    for cycle in range(5):
                        for state,t,hp,dark in [(0,0,5000,False),(0,90,4900,True),(1,89,4500,True),(1,0,4000,True),
                                               (0,0,3700,False),(0,0,3400,False),(1,5,3000,True),(2,2,3000,False),
                                               (1,120,1800,True),(1,11,0,False)]:
                            for late in order:
                                last=g.u(MATS+4);want=g.objects[0 if dark else 1]
                                first=g.u(MATS+20)==g.objects[5]
                                g.frame(late,state,t,actor,q,post,(cycle*0x2042)^0xffff,hp)
                                g.confirm(dark)
                                if dark:assert g.u(MATS)==g.u(MATS+4)==g.objects[0]
                                assert g.calls.count(MAIN+0x890ae8)==int(last!=want)+int(first and dark)
                                assert len(g.writes)==(3 if last!=want else 0)
                                count+=1
    print('PASS',count,'matched skin and hitzone updates across both IDs, solo and posted quests, normal and missing tags, health, timer, recovery and re-enrage. References balanced.')
    for late in [True,False]:
        g.load()
        g.frame(late,1);g.confirm(True)
        # Simulate a host rebind of the ordinary material during rage.
        g.w(MATS+4,g.objects[1]);g.w(g.objects[0]+8,1);g.w(g.objects[1]+8,2)
        g.frame(late,1);g.confirm(True)
        assert g.calls.count(MAIN+0x890ae8)==1
        g.load()
        g.frame(late,1);g.confirm(True)
        g.frame(late,0);g.confirm(False)
        # A shortened table takes the v8 exchange. A full table can then
        # come back during the same enrage. Finish the exchange first.
        g.load()
        g.w(A+0xfc,5)
        g.frame(late,1);g.confirm(True)
        assert g.u(MATS)==g.objects[1]
        g.w(A+0xfc,6)
        g.frame(late,1);g.confirm(True)
        g.frame(late,0);g.confirm(False)
        assert g.u(MATS)==g.objects[0]
        g.frame(late,1);g.confirm(True)
        g.w(A+0xf8,0)
        g.frame(late,0);assert g.seen()==g.calm
        g.load()
        g.frame(late,0);g.confirm(False)
    print('PASS Reloads, host resets, shortened tables, missing models and recovery. No global saved material pointer.')
    n=0
    for late in [False,True]:
        for actor in [3,3075,259,44,4140,0]:
            for q,post in [(Q,0),(11159,0),(11208,0),(Q,11208),(0,Q),(0,0)]:
                if (post or q)==Q and actor in (3,3075):continue
                for state in (1,0,2):
                    g.frame(late,state,440,actor,q,post)
                    assert not g.writes
                    g.confirm(False)
                    n+=1
        g.frame(late,1,valid=False)
        assert not g.writes
    print('PASS',n,'non-target calls, including normal Khezu, Red Khezu, small Giggi, other quests, plus missing records.')
    exercise(new)

def check_giggi(before,after):
    va,old=read(before)
    vb,new=read(after)
    assert va==vb==17 and len(old)==len(new)==336
    assert [r[:2] for r in old]==[r[:2] for r in new]
    assert [i for i in range(336) if old[i]!=new[i]]==[2,4,5,6,7,319,320,321]
    a,b=(tm.parse(rows[2][2]) for rows in (old,new))
    for k in ('vb','ib','remap','mesh_list','material_names'):
        assert a[k]==b[k]
    assert a['vertices']==441 and all(x['stride']==28 for x in a['mesh_list'])
    src,dst=vertices(a),vertices(b)
    err=0.;low=999.;count=ticks=0
    for j in range(4,8):
        d,e=old[j][2],new[j][2]
        assert clips(d,'<')==clips(e,'<')
        for i,h in enumerate(clips(e,'<')):
            if not h:continue
            assert d[h:h+64]==e[h:h+64]
            start,n,f=up('<3I',d,h)
            for k in range(start,start+36*n,36):
                if d[k+1]!=1 or d[k+3]==255:assert d[k:k+36]==e[k:k+36]
            ticks+=f;count+=1
            p=points(a,src,d,i,f);q=points(b,dst,e,i,f)
            assert np.isfinite(q).all()
            err=max(err,float(np.max(abs(q-1.5*p))))
            low=min(low,float(q[:,1,:356].min()))
    assert count==67 and ticks==10441 and err<.001 and low>=0,(count,ticks,err,low)
    print(f'PASS Giggi x1.50 on both meshes, all 441 vertices, {count} clips and {ticks:,} animation samples. Maximum position error {err:.8f} model units. Main mesh stays above local ground.')
    def compare(index,ranges):
        d=old[index][2];e=bytearray(new[index][2])
        for pos,n in ranges:
            x=np.array(up(f'<{n}f',d,pos));y=np.array(up(f'<{n}f',e,pos))
            assert np.allclose(1.5*x,y,atol=1e-6,rtol=1e-6)
            e[pos:pos+4*n]=d[pos:pos+4*n]
        assert e==d
    d=old[319][2]
    assert up('<I',d,8)==(5,)
    fields=[]
    for j in range(5):
        count,ptr=up('<2I',d,16+j*8)
        for k in range(count):
            p=ptr+48*k
            fields.extend([(p+12,4),(p+32,3)])
    assert len(fields)==10
    compare(319,fields)
    for i in (320,321):
        assert up('<I',old[i][2],8)==(2,)
        compare(i,[(32,7),(76,7)])
    print('PASS Five attack volumes, two body and two camera volumes resized proportionally. All 336 entries kept in order. The other 328 resources, including Giggi textures, stats, drops and AI, match v10 byte for byte.')
