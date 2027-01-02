"""Validate the released archive and sample both complete bomb motions."""
from bomb10 import *
from mesh10 import vertices
from keyeval import unpack

def canon(d,p):
    h,b,x=rawtrack(d,p)
    for o in (12,32):wr('<I',h,o,0)
    return h,b,x

def events(d,h):
    a=up('<I',d,h+52)[0];block=bytearray(d[a:a+320])
    for off in range(68,288,72):wr('<I',block,off,up('<I',block,off)[0]-a)
    return block

def timeline(d,slot):
    off=clips(d,'<')[slot]
    count,_,_,_,p,aux=up('<IHBBII',d,off)
    assert not aux
    bits=up('<I',d,p)[0]
    ids=up('<32H',d,p+4)
    n,pos=up('<II',d,p+324)
    frames=[]
    for i in range(n):
        b,duration=up('<II',d,pos+8*i)
        assert duration and b&~bits==0
        ids_on={v for k,v in enumerate(ids) if b&(1<<k)}
        frames.extend([ids_on]*duration)
    assert len(frames)==count-1
    return frames

def validate_motion(before,after):
    heads=clips(after,'<')
    assert clips(before,'<')==heads
    updated=[]
    for s,h in enumerate(heads):
        if not h:continue
        p,n=up('<2I',before,h);q,n2=up('<2I',after,h)
        assert n==n2 and before[h+8:h+52]==after[h+8:h+52]
        assert events(before,h)==events(after,h)
        for ix in range(n):
            a=p+ix*36;b=q+ix*36
            if canon(before,a)==canon(after,b):continue
            assert before[a:a+4]==after[b:b+4]
            dt,val=unpack(after,b)
            assert sum(dt)==274 and dt[-1]==0 and all(x>0 for x in dt[:-1])
            assert np.isfinite(val).all()
            updated.append((s,after[b+3]))
    assert updated==[(s,j) for s in (28,37) for j in (154,155,156,157)]
    print('PASS Only the four sac translation tracks in each of the two moves changed. Original body motion, event data, lengths and loop points preserved.')

def validate_effect(old,native,new,gas):
    assert gas==(EF_NAME,native[374][1],native[374][2])
    # Each referenced Basarios material, model, animation and sprite is
    # available in the target archive and identical to the original.
    for dst,src in [(215,220),(216,221),(217,222),(245,250),(246,251),(249,254),
                    (250,255),(275,287),(276,288),(393,371),(394,372),(395,373)]:
        assert new[dst]==native[src]
    paths={path for path,kind,raw in new}
    e=gas[2];groups=[]
    for i in range(up('<H',e,16)[0]):
        group,unit,life,move=up('<4I',e,48+i*16)
        ptr=48+(unit>>8)
        ref=ptr+(80 if (unit&255)==5 else 112)
        assert e[ref:ref+64].split(b'\0')[0].decode() in paths
        if group&255 in (1,6):
            assert unit&255==5 and e[ref:ref+64].split(b'\0')[0].decode()==new[395][0]
            groups.append(group&255)
    assert groups==[1,6]
    def cues(rows):
        return [(j,k,q,b,r) for j,k,q,b,p,r in records(rows[399][2])]
    entries=cues(new)
    assert [r for r in entries if r[1]!=EF_NAME]==cues(old)
    assert len(entries)==42
    source={q:r for j,k,q,b,p,r in records(native[413][2]) if j==2}
    for cue,donor,mask in [(340,60,2),(341,70,64)]:
        (j,k,q,b,r),=[v for v in entries if v[2]==cue]
        assert (j,k,b)==(1,EF_NAME,65535)
        assert up('<3f',r)==CENTER and up('<I',r,72)[0]==mask
        assert r[96:100]==source[donor][96:100] and r[82]==1
    print('PASS Both cues resolve to a private copy of the native Basarios gas effect. Its models, animation files, textures and masks resolve. All 40 earlier effect bindings are intact.')

def validate_bombs(old,new):
    hde=new[649][2];hts=new[650][2]
    rev=bytearray(hde);geom=bytearray(hts);psl=bytearray(new[402][2])
    n,p=up('<II',hts,16+8*20)
    assert n==1 and up('<3H',hts,p)==(255,0,0)
    radius,*center=up('<4f',hts,p+12)
    assert radius==351 and tuple(center)==CENTER
    geom[p+16:p+28]=old[650][2][p+16:p+28]
    assert bytes(geom)==old[650][2]
    model=tm.parse(new[6][2])
    for slot,index,land,fire in [(28,54,70,160),(37,53,54,144)]:
        pos=16+index*32
        assert hde[pos+18]==1 and hde[pos+25]==20
        first,duration=up('<HH',hde,pos)
        assert first==fire and duration==30 and first+duration<192
        rev[pos:pos+4]=old[649][2][pos:pos+4]
        d=new[10][2]
        world,root,pose=anchors(model,d,slot)
        z=vertices(model,pose)
        prev=anchors(model,old[10][2],slot)[2]
        assert np.array_equal(prev[:,:46],pose[:,:46]) and np.array_equal(prev[:,50:],pose[:,50:])
        assert np.isfinite(z).all()
        spread=np.ptp(z,axis=1)
        assert np.all(spread[land:fire+1].min(1)>150)
        assert np.max(np.abs(z[land:fire+1,:,1].min(1)))<.1
        assert np.linalg.norm(z[land:fire+1]-center,axis=2).max()<radius
        assert spread[fire+9:].max()<.1
        assert spread[fire,1]>1.3*spread[land+22,1]
        assert spread[land+43,0]>spread[land+29,0]
        assert spread[land+68,0]>spread[land+55,0]
        assert fire-land==90
        fx=timeline(new[402][2],slot)
        for tick,cues in enumerate(fx):
            hit=first<=tick<first+duration
            assert hit==(340 in cues)
            assert (fire<=tick<fire+6)==(341 in cues)
            assert cues.issubset({340,341})
        h=clips(psl,'<')[slot];base=up('<I',psl,h+8)[0];loc=up('<I',psl,base+328)[0]
        for off,length in [(base+4,4),(base+324,4),(loc,40)]:
            psl[off:off+length]=old[402][2][off:off+length]
        print(f'PASS Motion 2/{slot}, all 275 poses. Land {land}, burst {fire}, venom active {fire} through {fire+29}. The sac stays grounded during the 90-tick delay. No active bomb hit or gas before the burst.')
    assert rev==old[649][2] and psl==old[402][2]
    for slot in (12,3):
        assert timeline(old[402][2],slot)==timeline(new[402][2],slot)
    for idx in (27,56):assert hde[16+32*idx+18]==0
    print('PASS The two active windows and one shared center are the only changes in the damage files. Venom potency, radius and power preserved. No changes to the hatching move, spit or any other motion cue.')

def verify(old,bas,loaded):
    assert len(loaded)==672 and len(old)==671
    new=loaded.copy();gas=new.pop(399)
    assert [r[:2] for r in new]==[r[:2] for r in old]
    assert [i for i in range(671) if new[i]!=old[i]]==[10,399,402,649,650]
    validate_motion(old[10][2],new[10][2])
    validate_effect(old,bas,new,gas)
    validate_bombs(old,new)
    print('PASS 666 previous resources unchanged byte for byte, including skins, hitzones, part breaks, AI and rewards. Five resources edited and one private effect added.')
