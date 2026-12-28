"""Gigginox G2 v10. Delayed floor burst for only the two venom sac moves."""
from paths4 import *
from mesh10 import tm, anchors, np
from motion import rawtrack,packbank,clips
from pellet import records

G9='e05519771a74e004d168885f43aa156fa06dcea99e5c672c24134cc95ed8578e'
BAS='425ce10253270fcfda355a8d4e1cb859e06628f0b6ceca30556338162f57bb52'
BAS_PATH='romfs/nativeNX/arc/enemy/em004_00.arc'
EF_NAME=r'effect\em\em003\gnx10_gas'
# slot -> HDE index, original contact tick, landing tick.
BOMBS={28:(54,130,70),37:(53,114,54)}
DELAY=90
DURATION=30
CENTER=(6.,84.,-651.)
GROUND=np.array([CENTER[0],0.,CENTER[2]])
PEL=(340,341)

def track_values(m,d,slot):
    _,old,land=BOMBS[slot]
    fire=land+DELAY
    a,root,_=anchors(m,d,slot)
    # Original four world-space control points, converted back to the
    # motion's root-relative space after retiming. Only the sac moves.
    start=old-88
    q=np.zeros_like(a)
    q[start:land]=a[start:land]
    # Ease the bulb free of the tail and settle it at the center of the
    # future burst. Shrink and expand around the floor, never underground.
    base=a[old-25]-GROUND
    for t in range(land-11,land):
        k=(t-land+11)/11.
        k=k*k*(3.-2.*k)
        q[t]+=k*(GROUND+base*[.73,.66,.73]-q[t])
    for t in range(land,fire-7):
        dt=t-land
        weight=min(1.,dt/17.)
        weight=weight*weight*(3.-2.*weight)
        # Two small pressure pulses, the second faster as the sac swells.
        beat=.047*np.exp(-((dt-43)/5.)**2)+.072*np.exp(-((dt-68)/3.7)**2)
        w=.73+.27*weight+beat
        h=.66+.34*weight+1.27*beat
        q[t]=GROUND+base*[w,h,w]
    # Use the original terminal swell and collapse, now on the later beat.
    q[fire-7:fire+9]=a[old-7:old+9]
    q[start:fire+9]-=root[start:fire+9,None,:]
    return q,start,fire+8

def translation(head,values,start,end,loop):
    assert head[0:2]==bytes([4,1]) and head[3] in range(154,158)
    use=np.unique(np.r_[0,np.arange(start-1,end+2),loop,len(values)-1]).astype(int)
    lo=values.min(0); span=np.ptp(values,axis=0)
    assert (span>0).all()
    raw=np.rint((values[use]-lo)*65535/span).clip(0,65535)
    stream=np.column_stack((raw,np.diff(use,append=use[-1]))).astype('<u2').tobytes()
    return head,pack('<8f',*span,0.,*lo,1.),stream

def motion_bank(m,d):
    heads=clips(d,'<')
    out=bytearray(d[:up('<I',d,min(h for h in heads if h))[0]])
    for s,h in enumerate(heads):
        if not h:continue
        p,n,f,l=up('<4I',d,h)
        items=[rawtrack(d,j) for j in range(p,p+36*n,36)]
        if s in BOMBS:
            points,first,last=track_values(m,d,s)
            assert [r[0][3] for r in items[-16:-12]]==[154,155,156,157]
            for i in range(4):
                items[-16+i]=translation(items[-16+i][0],points[:,i],first,last,l)
        packbank(out,h,d,items)
    return bytes(out)

def gas(rows,bas):
    name,typ,gas=bas[374]
    assert name.endswith(r'em004_00_002') and gas[:4]==b'EFL\0'
    assert not any(k==EF_NAME for k,_,_ in rows)
    # The primary expansion and the low, fast ring share Basarios's
    # cm101_002. Existing assets in the Gigginox archive match exactly.
    for i,j in ((393,371),(394,372),(395,373)):
        assert rows[i]==bas[j]
    # Keep the native gas EFL and its timing. A private name prevents the
    # PEL entries from sharing any of the other em003 motion effects.
    rows.append((EF_NAME,typ,gas))
    d=rows[399][2]
    entries=list(records(d))
    h=next(p-len(k)-7 for j,k,q,b,p,r in entries if j==1)
    tail=next(p-len(k)-7 for j,k,q,b,p,r in entries if j==2)
    assert up('<I',d,h)==(17,) and up('<I',d,tail)==(23,)
    assert not set(PEL)&set(q for j,k,q,b,p,r in entries)
    out=bytearray(d[:tail])
    wr('<I',out,h,19)
    source={q:r for j,k,q,b,p,r in records(bas[413][2]) if j==2 and k==name}
    # Adapt the two purple gas layers to a motion cue, triggered on the
    # floor like the native 380 cue. Keep the independent group masks.
    for src,dst,mask,scale in [(60,340,2,.70),(70,341,64,.78)]:
        r=bytearray(source[src])
        assert up('<H',r,50)==(65535,) and up('<I',r,72)==(mask,)
        wr('<3f',r,0,*CENTER)
        wr('<3f',r,32,scale,scale,scale)
        wr('<H',r,48,dst)
        r[131]=0
        key=EF_NAME.encode()
        out+=bytes([len(key)])+key+b'\1\0'+r
    out+=d[tail:]
    change(rows,399,out)

def contact(rows):
    hde=bytearray(rows[649][2])
    hts=bytearray(rows[650][2])
    seq=bytearray(rows[402][2])
    assert [j for j in range(up('<I',hde,8)[0]) if hde[16+32*j+25]==20]==[53,54]
    num,off=up('<II',hts,16+8*20)
    assert num==1 and up('<3H',hts,off)==(255,0,0)
    assert up('<f',hts,off+12)==(351.,)
    wr('<3f',hts,off+16,*CENTER)
    for s,(idx,old,land) in BOMBS.items():
        fire=land+DELAY
        pos=16+idx*32
        assert up('<2H',hde,pos)==(old,22)
        assert hde[pos+18]==1 and hde[pos+25]==20
        wr('<2H',hde,pos,fire,DURATION)
        at=clips(seq,'<')[s]
        frames,_,_,_,p,aux=up('<IHBBII',seq,at)
        assert frames==275 and not aux and up('<IHH',seq,p)==(3,261,263)
        assert up('<II',seq,p+68)==(4,4)
        n,loc=up('<2I',seq,p+324)
        assert n==5 and fire+DURATION<192
        # Single rising edge per layer. The ring releases first. The main
        # gas dissipates after the damaging window. No repeated trigger.
        wr('<HH',seq,p+4,*PEL)
        wr('<I',seq,p+324,4)
        for i,(mask,length) in enumerate([(0,fire),(3,6),(1,DURATION-6),
                                           (0,frames-1-fire-DURATION),(0,0)]):
            wr('<II',seq,loc+8*i,mask,length)
    for i,d in [(649,hde),(650,hts),(402,seq)]:change(rows,i,d)

def update(rows,bas):
    out=rows.copy()
    m=tm.parse(rows[6][2])
    change(out,10,motion_bank(m,rows[10][2]))
    gas(out,bas)
    contact(out)
    # Place the EFL after its dependencies and before the PEL that uses it.
    out.insert(399,out.pop())
    return out
