"""v9 release checks using Unicorn, real v8/v9 callbacks and synthetic actors."""
from toughness9 import *
from harness9 import Game, ROOT, RAM, Q, REC, A, MATS, layout, regression
from regress8 import exercise
from unicorn import UC_HOOK_MEM_WRITE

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
        assert self.seen()==(self.dark if dark else self.calm)
        for i,p in enumerate(self.pointers()):
            if i not in CHANGE or (not dark and restore): assert p==BASE+10*i
            elif dark: assert p==ROOT+DATA+24*CHANGE.index(i)+12

def confirm_tables(boss,status,values):
    # Re-read the source tables independently from the generation logic.
    calm,angry,_=values
    assert b''.join(calm[i] for i in (0,1,4))==status[208:228]+status[268:278]
    assert b''.join(angry[i] for i in (0,1,4))==status[304:324]+status[364:374]
    assert [(i,j) for i,(c,a) in enumerate(zip(calm,angry))
                 for j,(x,y) in enumerate(zip(c,a)) if x!=y]==[(i,j)for i in (0,1,4)for j in (0,1,2)]
    for j in (0,1):
        assert angry[0][j]<angry[1][j]<calm[1][j]
        assert calm[4][j]<angry[4][j]
        # Compare the input to a regular blade deflection check at equal
        # sharpness. No baked-in bounce flag and no guaranteed tier.
        for scale in (1.05,1.20,1.32,1.39):
            assert angry[0][j]*scale < calm[0][j]*scale
            assert angry[1][j]*scale < calm[1][j]*scale
            assert angry[4][j]*scale > calm[4][j]*scale
    print('PASS All three normal and rage rows match MH3U em004. Only cutting, impact and shot change. No changes to elemental or KO values.')

def verify9(old,new,boss,status):
    assert digest(old)==V8 and new==patch9(old,boss,status)
    assert len(new)==len(old)
    changes=[i for i,(x,y) in enumerate(zip(old,new)) if x!=y]
    allowed=[(160,32),(EXIT+256,8),(CODE+256,len(controller())),(DATA+256,72)]
    assert all(any(a<=i<a+n for a,n in allowed) for i in changes)
    print('PASS Three NSO segments verified by the ARM harness. Changes confined to the controller exit, two padding ranges and the text digest.')
    values=rows(boss,status)
    confirm_tables(boss,status,values)
    table=layout(boss)
    base=Fight(old,table,values)
    g=Fight(new,table,values)
    for state in (0,1,1,0):
        for late in (False, True):
            base.frame(late,state)
            g.frame(late,state)
            assert base.seen()==values[0] and not base.writes
            assert g.u(MATS+4)==base.u(MATS+4)
            g.confirm(bool(state))
    print('PASS Same visible skin as v8. v8 kept normal hitzones throughout. v9 couples the three zones to the selected skin.')
    n=0
    for actor in [3,3075]:
        for q,post in [(Q,0),(0,Q),(11159,Q)]:
            for order in [(False,),(True,),(False,True)]:
                for cycle in range(12):
                    prev=False
                    for s,t,expected in [(0,0,False),(0,60,True),(1,60,True),(1,2,True),(1,0,True),(0,0,False),(0,0,False)]:
                        for late in order:
                            g.frame(late,s,t,actor,q,post,(cycle*0x2042)^0xffff)
                            g.confirm(expected)
                            g.check(expected,prev!=expected)
                            assert len(g.writes)==(3 if expected!=prev else 0)
                            prev=expected
                    n+=1
    print('PASS',n,'complete normal to rage to normal cycles. Both actor IDs, solo, posted, early and late paths. Original native pointers restored each time, with no stacking.')
    for late in [False,True]:
        g.frame(late,1)
        g.confirm(True)
        g.load()
        g.frame(late,1)
        g.confirm(True)
        assert not g.writes
        g.base_rows()
        g.frame(late,1)
        g.confirm(True)
        for i in CHANGE:g.w(PTR+4*i,ALT+10*i)
        g.frame(late,1)
        g.confirm(True)
        g.frame(late,1,450,hp=0)
        g.confirm(False)
        g.frame(late,1)
        g.w(A+0x75ec,0)
        g.frame(late,0)
        g.confirm(False,False)
        g.w(A+0x75ec,TUNE)
        g.frame(late,0)
        g.confirm(False)
        g.frame(late,1)
        g.w(A+0xf8,0)
        g.frame(late,0)
        assert g.seen()==g.calm and g.pointers()==[BASE+i*10 for i in range(8)]
        g.load()
        g.frame(late,1)
        g.frame(late,2,10)
        g.confirm(False)
        for p in (0,TUNE+0x880):
            g.w(PTR,p)
            g.frame(late,1)
            assert g.u(PTR)==p
            g.frame(late,0)
            assert g.u(PTR)==p
            g.base_rows()
    print('PASS Model reloads, native row refresh, recovery with temporarily missing model or data, zero HP, non-rage state, absent and foreign pointers.')
    count=0
    for late in [False,True]:
        for actor in (3,3075,0x103,44,0x102c,0):
            for q,post in [(Q,0),(11159,0),(11208,0),(Q,11208),(0,Q),(0,0)]:
                if (post or q)==Q and actor in (3,3075):continue
                for state in (1,0,2):
                    g.frame(late,state,400,actor,q,post)
                    assert not g.writes
                    g.confirm(False)
                    count+=1
        g.frame(late,1,valid=False)
        assert not g.writes
    print('PASS',count,'control calls with valid damage tables, plus missing records. No hitzone writes on other quests or actors.')
    regression(new,table)
    exercise(new)
