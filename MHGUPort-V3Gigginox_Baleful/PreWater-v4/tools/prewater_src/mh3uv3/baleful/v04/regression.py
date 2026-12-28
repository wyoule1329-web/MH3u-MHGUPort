"""Independently check both texture and damage decisions from the packaged files."""
from harness14 import Game,ROOT,RAM,A,MATS,Q,REC,MAIN,layout
from unicorn import UC_HOOK_MEM_WRITE
from arcpack import read
from arm import digest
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
        pos=256+DATA+j*24
        assert mod[pos+2:pos+12]==calm[i]
        angry[i]=mod[pos+12:pos+22]
        assert angry[i][3:]==calm[i][3:]
    return calm,angry,other


def maps(after):

    version,rows=read(after)
    assert version==17 and len(rows)==672
    m=rows[5][2]
    o=up('<I',m,24)[0]
    size,_,start=up('<3I',m,o+48)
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
        if i>=5:assert f==60 and flags==5
    assert [k for _,k in actions]==[4,1,1,4,4,4,1]
    assert [a for a,_ in actions[-2:]]==[crc32(x)^0xffffffff for x in (b'G2N',b'G2R')]
    assert len(set(x for x,_ in actions))==7
    return rows,actions

