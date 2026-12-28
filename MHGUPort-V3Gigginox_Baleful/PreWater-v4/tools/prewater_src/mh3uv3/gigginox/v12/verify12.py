"""Independently check both texture and damage decisions from the packaged files."""
from harness12 import Game,ROOT,RAM,A,MATS,Q,REC,MAIN,layout
from unicorn import UC_HOOK_MEM_WRITE
from regress8 import exercise
from arcpack import read
from skin12 import V11,BOSS11,TRACK,START,END,digest
from struct import unpack_from as up
from zlib import crc32
CHANGE=(0,1,4)
DATA=0x178f40

TUNE=RAM+0x4a000
BASE=TUNE+0x400
ALT=TUNE+0x500
PTR=REC+0x418

class Fight(Game):
    def __init__(self,module,table,values,clips):
        super().__init__(module,table,clips)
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
    def confirm(self,dark,swap=True,anim=True):
        obj=[self.u(MATS+4*i) for i in range(6)]
        assert obj[2:]==self.objects[2:]
        assert all(self.u(x+8)==1 for x in self.objects)
        assert obj[:2]==(self.objects[1::-1] if dark and swap else self.objects[:2])
        group=self.u(A+0x110)&0x10001
        assert group==(0x10000 if dark and not swap else 1)
        # Test the albedo key separately, even when the exchange already
        # made the dark draw visible, including a stale cached m03 draw.
        if anim:
            mat=self.objects[1]
            j=self.u(mat+0x68)&0xffff
            assert j==(6 if dark else 5)
            assert self.clips[j][1]==(1 if dark else 4)
        shown=obj[1 if group==1 else 0]
        assert shown==self.objects[0 if dark else 1]
        assert self.seen()==(self.dark if dark else self.calm)
        for i,p in enumerate(self.pointers()):
            if i not in CHANGE or not dark: assert p==BASE+10*i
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


def maps(before,after):
    assert digest(before)==BOSS11
    old=read(before)[1]
    version,rows=read(after)
    assert version==17 and len(rows)==672
    assert [i for i in range(len(rows)) if rows[i]!=old[i]]==[0,3,5]
    assert [i for i in range(672) if rows[i][2]!=old[i][2]]==[5]
    assert all(rows[i][1]==old[i][1] for i in range(672))
    assert digest(rows[0][2])=='84612b4bd16f02a89677e1e609733e16e4374c0e55141c2468f53b89c46c47cd'
    assert digest(rows[3][2])=='94a96bc8b31ea00bb89f33df21f98c87d3e983969f402338cfe78fe223d63cc4'
    m=rows[5][2];orig=old[5][2]
    assert len(m)==len(orig)
    n,nt,_,p,o=up('<5I',m,8)
    assert (n,nt)==(8,7)
    changed=bytearray(orig)
    for i in range(nt):
        pos=p+i*76+12
        key=m[pos:pos+64].rstrip(b'\0').decode('ascii')
        assert len([1 for k,t,_ in rows if k==key and t==0x241f5deb])==1
        if i in (0,3):
            assert key==rows[i][0] and key!=old[i][0]
            changed[pos:pos+64]=m[pos:pos+64]
    size,_,start=up('<3I',m,o+48)
    assert start==up('<I',orig,o+56)[0]
    changed[o+48:o+52]=m[o+48:o+52]
    changed[start:start+444]=m[start:start+444]
    assert changed==m
    assert not any(m[start+size:start+444])
    d=m[start:start+size]
    assert up('<I',d)==(7,)
    actions=[]
    for i,pos in enumerate(up('<7I',d,4)):
        f,flags,cb,name,track=up('<5I',d,pos)
        assert flags in (4,5) and not cb and track==pos+20
        assert up('<IBBH',d,track)==(0xcd06f371,3,2,0)
        t0,k0,t1,k1=up('<4I',d,track+8)
        assert t0==0 and t1==f and k0==k1 and k0 in (1,4)
        actions.append((name,k0))
        if i<5:
            at=start+up('<I',orig,start+4+i*4)[0]
            a,b,_,c=up('<4I',orig,at)
            assert (a,b&1,c)==(f,flags&1,name)
        else:assert f==60 and flags==5
    assert [k for _,k in actions]==[4,1,1,4,4,4,1]
    assert [a for a,_ in actions[-2:]]==[crc32(x)^0xffffffff for x in (b'G2N',b'G2R')]
    assert len(set(x for x,_ in actions))==7
    print('PASS 672 boss resources retained. Only the material library changed content. Both original MH3U texture payloads have independent names. All seven map tracks resolve, including calm and rage at both endpoints.')
    return rows,actions

def verify(old,new,before,after):
    assert digest(old)==V11 and len(old)==len(new)
    assert all(160<=i<192 or 256+START<=i<256+END or
               256+TRACK<=i<256+0x179000 for i,(a,b) in enumerate(zip(old,new)) if a!=b)
    rows,clips=maps(before,after)
    table=layout(after)
    values=zones(new,rows)
    assert values==zones(old,rows)
    assert all((a>b)==(i!=4) and a!=b for i in CHANGE for a,b in zip(values[0][i][:3],values[1][i][:3]))
    g=Fight(new,table,values,clips)
    count=0
    for actor in (3,3075):
        for q,post in [(Q,0),(0,Q),(11159,Q)]:
            for order in [(True,),(False,),(False,True)]:
                for flags in [(1,3),(0,0),(1,0),(0,3)]:
                    g.load()
                    tagged=flags==(1,3)
                    for x,tag in zip(g.objects,flags):g.w(x+0x18,tag<<22)
                    for repeat in range(5):
                        for state,t,hp,dark in [(0,0,5000,False),(0,90,4900,True),(1,89,4500,True),
                            (1,0,4000,True),(0,0,3700,False),(0,0,3400,False),(1,5,3000,True),
                            (2,2,3000,False),(1,120,1800,True),(1,11,0,False)]:
                            for late in order:
                                last=g.u(g.objects[1]+0x68)&65535
                                changed=last!=(6 if dark else 5)
                                g.frame(late,state,t,actor,q,post,(repeat*0x2042)^0xffff,hp)
                                g.confirm(dark,tagged)
                                assert g.calls.count(MAIN+0xb0cab0)==int(changed)
                                assert g.calls.count(MAIN+0x890ae8)==2*int(changed and tagged and last!=65535)
                                count+=1
    print('PASS',count,'ARM callback updates. Both actor IDs, both hooks, local and posted quests, valid and missing material tags. The selected albedo, visual body and head, neck and tail rows match throughout rage, recovery, repeated cycles and death.')
    for late in (True,False):
        g.load()
        for timer in (-1.,float('nan'),float('inf'),36000):
            g.frame(late,0,timer);g.confirm(False)
        # Clear the private track or replace it with an unrelated host
        # action, including a host reset of the body to the original slot.
        for dark in (True,False,True,False):
            for other in (65535,0,1,2,3,4):
                g.load()
                g.frame(late,int(dark));g.confirm(dark)
                g.w(g.objects[1]+0x68,other)
                for i in range(2):g.w(MATS+4*i,g.objects[i])
                g.frame(late,int(dark));g.confirm(dark)
                assert g.calls.count(MAIN+0xb0cab0)==1
                g.frame(late,int(dark));g.confirm(dark)
                assert MAIN+0xb0cab0 not in g.calls
        # Only the v8 exchange is available when the animation set
        # hasn't loaded yet. Resume animation when the set reappears.
        g.load()
        g.w(g.objects[1]+0x74,0)
        for dark in (True,False,True):
            g.frame(late,int(dark));g.confirm(dark,True,False)
        g.w(g.objects[1]+0x74,g.objects[1]+0x80)
        g.frame(late,1);g.confirm(True)
        g.w(g.objects[1]+0x18,0)
        g.frame(late,0)
        assert g.u(A+0x110)&0x10001==65536 and g.u(MATS)==g.objects[1]
        assert g.u(g.objects[1]+0x68)==5 and g.seen()==g.calm
        g.load()
        for n in (0,1,2,5,6,17):
            g.w(A+0xfc,n)
            for dark in (True,False):
                g.frame(late,int(dark))
                if 2<=n<=16:g.confirm(dark)
                else:assert g.calls==[MAIN+0x8172c] and g.seen()==(g.dark if dark else g.calm)
        g.w(A+0xfc,6)
        g.w(A+0xf8,0)
        g.frame(late,1);assert g.seen()==g.dark
        g.frame(late,0);assert g.seen()==g.calm
    print('PASS Host material resets, wrong clips, invalid timers, temporarily absent model or animation set, shortened tables and model reloads. Stable frames do not restart playback.')
    g.load()
    n=0
    for late in (False,True):
        for actor in (3,3075,259,44,4140,0):
            for q,post in [(Q,0),(11159,0),(11208,0),(Q,11208),(0,Q),(0,0)]:
                if (post or q)==Q and actor in (3,3075):continue
                for state in (1,0,2):
                    g.frame(late,state,440,actor,q,post)
                    assert not g.writes
                    n+=1
        g.frame(late,1,valid=False)
        assert not g.writes
    print('PASS',n,'non-target calls plus absent records. The skin controller left other quests, Khezu, Red Khezu and Giggi untouched.')
    exercise(new)
