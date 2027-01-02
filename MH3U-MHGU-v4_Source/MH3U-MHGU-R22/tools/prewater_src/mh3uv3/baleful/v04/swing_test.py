"""Execute the mod sweep controller with simulated game calls for both hunts."""
from pathlib import Path
from battlecheck import Battle,reg,A,REC,ROOT
from sweepfix import MOD,REGULAR,BALEFUL,FRONT,REAR

def check(root,qid,actor,arc,base):
    reg.DATA=base
    g=Battle((root/MOD).read_bytes(),(root/arc).read_bytes())
    count=0
    for speed in [1,2.5]:
        for rear,plan in enumerate((FRONT,REAR)):
            for i,(a,b,c,d) in plan.items():
                motion=512+i
                g.attacks.clear()
                g.clears.clear()
                g.w(A+0x73e8,100+i)
                t=0
                while t<d+3:
                    for _ in range(2 if speed>1 else 1):
                        g.run(motion,t,state=int(t>=(a+b)//2),actor=actor if speed>1 else 3,
                              q=0 if speed>1 else qid,posted=qid if speed>1 else 0)
                        count+=1
                    t+=speed
                assert len(g.attacks)==2,(motion,g.attacks)
                for k,(m,t,start,duration,power,reaction,shape) in enumerate(g.attacks):
                    lo,end=((a,b),(c,d))[k]
                    assert m==motion and lo<=t<lo+speed and start==0 and int(t)+duration==end
                    assert (power,reaction,shape)==(((30,2,29),(50,2,29)),((25,1,14),(40,2,14)))[rear][k]
                assert g.u(REC+0xa84)==65535 and len(g.clears)==4
                assert not g.u(ROOT+0x251f80+24)
    for orig,after in g.copied:
        assert all(j in (2,3,4,5,6,7,25) for j,(x,y) in enumerate(zip(orig,after)) if x!=y)
    print('PASS',qid,count,'action samples. All 14 passes, two speeds, hit stop, no repeat requests.')
    for move in (0x201,0x202):
        g.attacks.clear()
        for options in [{'q':11159},{'q':qid,'actor':259},{'posted':11159},{'q':qid,'hp':0}]:
            g.run(move,40,**options)
        assert not g.attacks
        g.run(move,40,q=qid)
        assert len(g.attacks)==1
        g.run(0x229,41,q=qid)
        assert g.u(REC+0xa84)==65535
        g.run(move,40,q=qid)
        g.w(REC+0xa84,5001)
        g.run(move,57,q=qid)
        assert g.u(REC+0xa84)==5001
        g.mismatch=True
        before=len(g.copied)
        g.run(move,89 if move==0x201 else 65,q=qid)
        assert len(g.copied)==before+1 and g.copied[-1][0]==g.copied[-1][1]
        g.mismatch=False
        g.run(0x229,98,q=qid)
    print('PASS interruption, serial ownership, unrelated quests, Red Khezu and dead actors.')

if __name__=='__main__':
    check(Path('Patch'),11162,3075,REGULAR,0x178f40)
    check(Path('Patch'),11163,3331,BALEFUL,0x173200)
